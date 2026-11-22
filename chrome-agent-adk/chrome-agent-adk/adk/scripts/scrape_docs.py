#!/usr/bin/env python3
"""Full-coverage Chrome / Playwright documentation scraper.

Discovers URLs from llms.txt and live sidebar navigation, expands all interactive
tabs/accordions, captures 100% of header + body text (preferring raw .md or
Copy-page Markdown merged with DOM header metadata), writes deterministic Markdown
files, maintains _manifest.json and INDEX.md, and logs progress to task-log.md.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse

from normalize_markdown import (
    atomic_write_text,
    canonicalize_url,
    domain_to_slug,
    utc_now,
    write_normalized_document,
)

MD_LINK_RE = re.compile(r"\[[^\]]+\]\((https?://[^)\s]+|/[^)\s]+)\)")


def fetch_text_http(url: str, timeout: int = 20) -> tuple[int, str, str]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "ChromeADK-DocScraper/1.0 (+https://code.claude.com/docs/en/overview)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            ctype = resp.headers.get("Content-Type", "")
            return resp.status, ctype, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, "", ""
    except Exception:
        return 0, "", ""


def discover_urls_from_llms_txt(llms_url: str, url_prefix: str | None) -> list[str]:
    status, _, text = fetch_text_http(llms_url)
    if status != 200 or not text:
        return []
    found: list[str] = []
    for match in MD_LINK_RE.finditer(text):
        raw_href = match.group(1).strip()
        abs_url = canonicalize_url(urljoin(llms_url, raw_href))
        if abs_url.endswith((".png", ".jpg", ".svg", ".pdf", ".zip")):
            continue
        if url_prefix and not abs_url.startswith(url_prefix):
            continue
        found.append(abs_url)
    return list(dict.fromkeys(found))


def load_manifest(manifest_path: Path, domain: str, start_url: str) -> dict[str, Any]:
    if manifest_path.exists():
        return json.loads(manifest_path.read_text(encoding="utf-8"))
    return {
        "schema_version": "1.0.0",
        "domain": domain,
        "start_url": start_url,
        "updated_at": utc_now(),
        "summary": {"discovered": 0, "completed": 0, "blocked": 0, "failed": 0},
        "pages": {},
    }


def save_manifest_and_index(manifest_path: Path, manifest: dict[str, Any]) -> None:
    pages = manifest["pages"]
    manifest["updated_at"] = utc_now()
    manifest["summary"] = {
        "discovered": len(pages),
        "completed": sum(1 for p in pages.values() if p.get("status") == "completed"),
        "blocked": sum(1 for p in pages.values() if p.get("status") == "blocked"),
        "failed": sum(1 for p in pages.values() if p.get("status") == "failed"),
    }
    atomic_write_text(manifest_path, json.dumps(manifest, indent=2, sort_keys=True) + "\n")

    # Regenerate INDEX.md grouped by section
    lines = [
        f"# Scraped Documentation Index: `{manifest['domain']}`\n",
        f"- **Start URL**: {manifest['start_url']}",
        f"- **Updated (UTC)**: `{manifest['updated_at']}`",
        f"- **Completed**: {manifest['summary']['completed']} / {manifest['summary']['discovered']}\n",
        "| Section | Title | File | Status |",
        "|---|---|---|---|",
    ]
    for url, meta in sorted(pages.items(), key=lambda kv: (kv[1].get("section", ""), kv[1].get("file", ""))):
        rel = meta.get("file", "")
        link = f"[`{rel}`]({rel})" if rel else "-"
        lines.append(
            f"| {meta.get('section', 'root')} | {meta.get('title', url)} | {link} | `{meta.get('status')}` |"
        )
    atomic_write_text(manifest_path.parent / "INDEX.md", "\n".join(lines) + "\n")


def append_task_log(log_file: str | None, session: str, task_id: str, action: str, target: str, status: str, notes: str) -> None:
    if not log_file:
        return
    logger_script = Path(__file__).with_name("task_logger.py")
    if not logger_script.exists():
        return
    subprocess.run(
        [
            sys.executable,
            str(logger_script),
            "log",
            "--log",
            log_file,
            "--session",
            session,
            "--task-id",
            task_id,
            "--action",
            action,
            "--target",
            target,
            "--status",
            status,
            "--notes",
            notes,
        ],
        check=False,
        capture_output=True,
    )


async def expand_tabs_and_extract_html(page: Any) -> tuple[str, str | None]:
    """Expand interactive tabs/details and try Copy-page clipboard capture."""
    # Open all <details> elements
    await page.evaluate(
        "() => { document.querySelectorAll('details').forEach(d => d.open = true); }"
    )

    # Expand every [role="tab"] and collect any hidden panel HTML into a hidden container
    extra_tab_html = await page.evaluate(
        """async () => {
            const chunks = [];
            const tabs = Array.from(document.querySelectorAll('[role="tab"]'));
            for (const tab of tabs) {
                if (tab.getAttribute('aria-selected') === 'true') continue;
                try {
                    tab.click();
                    await new Promise(r => setTimeout(r, 80));
                    const panelId = tab.getAttribute('aria-controls');
                    const panel = panelId ? document.getElementById(panelId) : null;
                    if (panel && panel.innerHTML.trim()) {
                        const label = (tab.innerText || tab.textContent || 'Tab').trim();
                        chunks.push(`<section data-captured-tab="true"><h4>Tab: ${label}</h4>${panel.innerHTML}</section>`);
                    }
                } catch (_) {}
            }
            return chunks.join('\\n');
        }"""
    )

    # Attempt Copy page button clipboard capture if present
    copied_md: str | None = None
    try:
        copy_btn = page.get_by_role("button", name=re.compile(r"copy page", re.I)).first
        if await copy_btn.count() > 0:
            await copy_btn.click(timeout=2000)
            await page.wait_for_timeout(150)
            clip = await page.evaluate("() => navigator.clipboard.readText()")
            if isinstance(clip, str) and len(clip.strip()) > 100:
                copied_md = clip
    except Exception:
        copied_md = None

    html = await page.content()
    if extra_tab_html:
        html = html.replace("</main>", f"{extra_tab_html}</main>", 1) if "</main>" in html else html + extra_tab_html
    return html, copied_md


async def crawl_playwright(args: argparse.Namespace, urls: list[str], manifest: dict[str, Any], manifest_path: Path) -> None:
    try:
        from playwright.async_api import async_playwright
    except ImportError as exc:
        raise RuntimeError(
            "playwright is not installed. Run `bash adk/scripts/setup_chrome_adk.sh` or use `--mode http`."
        ) from exc

    sem = asyncio.Semaphore(max(1, args.concurrency))
    output_dir = Path(args.output_dir)

    async with async_playwright() as pw:
        if args.mode == "cdp":
            browser = await pw.chromium.connect_over_cdp(args.cdp_url)
            context = browser.contexts[0] if browser.contexts else await browser.new_context()
        else:
            launch_kwargs: dict[str, Any] = {"headless": not args.headed}
            if args.channel:
                launch_kwargs["channel"] = args.channel
            browser = await pw.chromium.launch(**launch_kwargs)
            context = await browser.new_context(permissions=["clipboard-read", "clipboard-write"])

        # Optional live sidebar discovery from start_url when not --single-page
        if not args.single_page and len(urls) <= 1:
            p0 = await context.new_page()
            await p0.goto(args.start_url, wait_until="networkidle", timeout=60000)
            hrefs = await p0.evaluate("() => Array.from(document.querySelectorAll('a[href]')).map(a => a.href)")
            await p0.close()
            prefix = args.url_prefix or f"{urlparse(args.start_url).scheme}://{urlparse(args.start_url).netloc}/"
            for h in hrefs:
                c = canonicalize_url(h)
                if c.startswith(prefix) and c not in urls:
                    urls.append(c)

        async def scrape_one(target_url: str) -> None:
            if args.resume and manifest["pages"].get(target_url, {}).get("status") == "completed":
                return
            async with sem:
                page = await context.new_page()
                try:
                    resp = await page.goto(target_url, wait_until="networkidle", timeout=60000)
                    status = resp.status if resp else 0
                    if status >= 400:
                        manifest["pages"][target_url] = {
                            "file": "",
                            "title": target_url,
                            "status": "blocked" if status in (401, 403, 429) else "failed",
                            "error": f"HTTP {status}",
                            "scraped_at": utc_now(),
                        }
                        return

                    html, copied_md = await expand_tabs_and_extract_html(page)
                    if copied_md:
                        # Extract header metadata from live HTML while using raw Markdown body
                        from normalize_markdown import extract_from_html

                        dom_meta = extract_from_html(html, target_url)
                        record = write_normalized_document(
                            url=target_url,
                            raw_content=copied_md,
                            input_format="markdown",
                            output_dir=output_dir,
                            extraction_method="copy-page-markdown",
                            extra_meta={
                                "title": dom_meta["title"],
                                "description": dom_meta["description"],
                                "breadcrumbs": dom_meta["breadcrumbs"],
                            },
                        )
                    else:
                        record = write_normalized_document(
                            url=target_url,
                            raw_content=html,
                            input_format="html",
                            output_dir=output_dir,
                            extraction_method="cdp-dom" if args.mode == "cdp" else "playwright-dom",
                        )
                    manifest["pages"][target_url] = record
                except Exception as exc:
                    manifest["pages"][target_url] = {
                        "file": "",
                        "title": target_url,
                        "status": "failed",
                        "error": f"{type(exc).__name__}: {exc}",
                        "scraped_at": utc_now(),
                    }
                finally:
                    await page.close()
                    save_manifest_and_index(manifest_path, manifest)
                    if args.delay_ms > 0:
                        await asyncio.sleep(args.delay_ms / 1000.0)

        await asyncio.gather(*(scrape_one(u) for u in urls))
        if args.mode != "cdp":
            await browser.close()


def crawl_http(args: argparse.Namespace, urls: list[str], manifest: dict[str, Any], manifest_path: Path) -> None:
    output_dir = Path(args.output_dir)
    for target_url in urls:
        if args.resume and manifest["pages"].get(target_url, {}).get("status") == "completed":
            continue
        # Check raw .md endpoint first
        md_status, md_ctype, md_text = fetch_text_http(f"{target_url}.md")
        if md_status == 200 and "html" not in md_ctype.lower() and not md_text.lstrip().startswith("<"):
            record = write_normalized_document(
                url=target_url,
                raw_content=md_text,
                input_format="markdown",
                output_dir=output_dir,
                extraction_method="raw-markdown-http",
            )
            manifest["pages"][target_url] = record
        else:
            status, _, html = fetch_text_http(target_url)
            if status != 200 or not html:
                manifest["pages"][target_url] = {
                    "file": "",
                    "title": target_url,
                    "status": "blocked" if status in (401, 403, 429) else "failed",
                    "error": f"HTTP {status}",
                    "scraped_at": utc_now(),
                }
            else:
                record = write_normalized_document(
                    url=target_url,
                    raw_content=html,
                    input_format="html",
                    output_dir=output_dir,
                    extraction_method="http-html",
                )
                manifest["pages"][target_url] = record
        save_manifest_and_index(manifest_path, manifest)


def main() -> int:
    parser = argparse.ArgumentParser(description="Full-coverage Chrome/Playwright documentation scraper.")
    parser.add_argument("--start-url", required=True, help="Primary documentation URL")
    parser.add_argument("--llms-txt", default="", help="Optional llms.txt index URL")
    parser.add_argument("--url-prefix", default="", help="Optional URL prefix filter")
    parser.add_argument("--output-dir", default="knowledge/scraped", help="Output root directory")
    parser.add_argument("--mode", choices=("playwright", "cdp", "http"), default="playwright")
    parser.add_argument("--cdp-url", default="http://127.0.0.1:9222", help="CDP endpoint for --mode cdp")
    parser.add_argument("--channel", default="chrome", help="Playwright browser channel (chrome, msedge, or '')")
    parser.add_argument("--headed", action="store_true", help="Launch visible Chrome window")
    parser.add_argument("--single-page", action="store_true", help="Scrape only --start-url")
    parser.add_argument("--resume", action="store_true", help="Skip already-completed URLs in _manifest.json")
    parser.add_argument("--concurrency", type=int, default=3)
    parser.add_argument("--delay-ms", type=int, default=250)
    parser.add_argument("--log-file", default="adk/task-log.md")
    parser.add_argument("--session", default="")
    args = parser.parse_args()

    start_url = canonicalize_url(args.start_url)
    domain = domain_to_slug(start_url)
    manifest_path = Path(args.output_dir) / domain / "_manifest.json"
    manifest = load_manifest(manifest_path, domain, start_url)

    urls = [start_url]
    if not args.single_page and args.llms_txt:
        discovered = discover_urls_from_llms_txt(args.llms_txt, args.url_prefix or None)
        for u in discovered:
            if u not in urls:
                urls.append(u)

    if args.mode == "http":
        crawl_http(args, urls, manifest, manifest_path)
    else:
        asyncio.run(crawl_playwright(args, urls, manifest, manifest_path))

    summary = manifest["summary"]
    status = "COMPLETED" if summary["failed"] == 0 and summary["blocked"] == 0 else "PARTIAL"
    append_task_log(
        args.log_file,
        args.session,
        "T-SCRAPE",
        "SCRAPE_SITE" if not args.single_page else "SCRAPE_PAGE",
        start_url,
        status,
        f"completed={summary['completed']}/{summary['discovered']} blocked={summary['blocked']} failed={summary['failed']}",
    )
    print(json.dumps({"manifest": str(manifest_path), "summary": summary}, indent=2))
    return 0 if status == "COMPLETED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
