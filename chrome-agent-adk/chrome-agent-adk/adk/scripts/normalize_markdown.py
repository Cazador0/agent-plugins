#!/usr/bin/env python3
"""Deterministic HTML/Markdown normalizer, frontmatter builder, and path resolver.

Converts scraped HTML or copied Markdown strings into UTF-8 Markdown files with
standardized YAML frontmatter, SHA-256 content hashes, and collision-free paths.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urljoin, urlparse

try:
    from bs4 import BeautifulSoup
except ImportError:  # pragma: no cover
    BeautifulSoup = None  # type: ignore[assignment]

try:
    import html2text
except ImportError:  # pragma: no cover
    html2text = None  # type: ignore[assignment]

TRACKING_PARAMS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "gclid",
    "ref",
}
LOCALE_RE = re.compile(r"^[a-z]{2}(?:-[a-z]{2})?$")
NOISE_SELECTORS = (
    "script",
    "style",
    "noscript",
    "svg",
    "iframe",
    "nav",
    "footer",
    "[aria-label='Breadcrumb']",
    "[data-testid='feedback']",
    ".feedback",
)


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def canonicalize_url(url: str) -> str:
    parsed = urlparse(url.strip())
    scheme = (parsed.scheme or "https").lower()
    netloc = parsed.netloc.lower()
    path = re.sub(r"/{2,}", "/", parsed.path or "/")
    if path != "/" and path.endswith("/"):
        path = path[:-1]
    return f"{scheme}://{netloc}{path}"


def slugify_segment(segment: str, max_len: int = 80) -> str:
    raw = unquote(segment).strip().lower()
    raw = re.sub(r"\.(html?|mdx?)$", "", raw)
    slug = re.sub(r"[^a-z0-9]+", "-", raw).strip("-")
    if not slug:
        slug = "index"
    if len(slug) > max_len:
        digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:8]
        slug = f"{slug[: max_len - 9].rstrip('-')}-{digest}"
    return slug


def domain_to_slug(url: str) -> str:
    host = urlparse(url).netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    return slugify_segment(host.replace(".", "-"))


def resolve_output_path(url: str, output_dir: Path) -> tuple[Path, dict[str, str]]:
    """Map a URL to <output_dir>/<domain-slug>/<locale>/<section...>/<page>.md."""
    canon = canonicalize_url(url)
    parsed = urlparse(canon)
    d_slug = domain_to_slug(canon)
    parts = [p for p in parsed.path.split("/") if p and p not in {".", ".."}]

    locale = "default"
    if parts and LOCALE_RE.match(parts[0].lower()):
        locale = parts.pop(0).lower()
    elif len(parts) >= 2 and LOCALE_RE.match(parts[1].lower()):
        locale = parts.pop(1).lower()

    if not parts:
        rel_parts = [locale, "index.md"]
        section = "root"
    elif len(parts) == 1:
        page = slugify_segment(parts[0])
        rel_parts = [locale, f"{page}.md"]
        section = "root"
    else:
        dirs = [slugify_segment(p) for p in parts[:-1]]
        page = slugify_segment(parts[-1])
        rel_parts = [locale, *dirs, f"{page}.md"]
        section = dirs[-1]

    domain_root = (output_dir / d_slug).resolve()
    target = (domain_root.joinpath(*rel_parts)).resolve()
    if not target.is_relative_to(domain_root):
        raise ValueError(f"Refusing path traversal outside {domain_root}: {target}")

    meta = {
        "canonical_url": canon,
        "domain": d_slug,
        "locale": locale,
        "section": section,
        "rel_path": target.relative_to(domain_root).as_posix(),
    }
    return target, meta


def clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\ufeff", "").replace("\u200b", "").replace("\u00a0", " ")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def extract_from_html(html: str, base_url: str) -> dict[str, Any]:
    """Extract header metadata and lossless Markdown body from raw HTML."""
    if BeautifulSoup is None:
        raise RuntimeError("beautifulsoup4 is required for HTML extraction.")

    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    meta_desc = ""
    desc_tag = soup.find("meta", attrs={"name": "description"}) or soup.find(
        "meta", attrs={"property": "og:description"}
    )
    if desc_tag and desc_tag.get("content"):
        meta_desc = str(desc_tag["content"]).strip()

    canon_tag = soup.find("link", attrs={"rel": "canonical"})
    canonical_url = (
        canonicalize_url(urljoin(base_url, str(canon_tag["href"])))
        if canon_tag and canon_tag.get("href")
        else canonicalize_url(base_url)
    )

    breadcrumbs: list[str] = []
    bc_nav = soup.find("nav", attrs={"aria-label": re.compile("breadcrumb", re.I)})
    if bc_nav:
        breadcrumbs = [
            el.get_text(" ", strip=True)
            for el in bc_nav.find_all(["a", "span", "li"])
            if el.get_text(" ", strip=True)
        ]
        # Deduplicate while preserving order
        breadcrumbs = list(dict.fromkeys(breadcrumbs))

    main = (
        soup.find("article")
        or soup.find("main")
        or soup.find(attrs={"role": "main"})
        or soup.body
        or soup
    )

    # Remove UI noise inside main (copy buttons inside code blocks, scripts, styles)
    for selector in NOISE_SELECTORS:
        for node in main.select(selector):
            node.decompose()
    for btn in main.find_all("button"):
        label = btn.get_text(" ", strip=True).lower()
        if label in {"copy", "copy page", "copied", "yes", "no"}:
            btn.decompose()

    # Rewrite relative links to absolute URLs
    for a in main.find_all("a", href=True):
        href = str(a["href"]).strip()
        if href and not href.startswith(("#", "mailto:", "javascript:")):
            a["href"] = urljoin(canonical_url, href)

    h1_tag = main.find("h1")
    h1 = h1_tag.get_text(" ", strip=True) if h1_tag else title
    toc = [
        h.get_text(" ", strip=True)
        for h in main.find_all(["h2", "h3"])
        if h.get_text(" ", strip=True)
    ]

    # Convert HTML to Markdown preserving code blocks and tables
    if html2text is not None:
        conv = html2text.HTML2Text()
        conv.body_width = 0
        conv.ignore_links = False
        conv.ignore_images = False
        conv.protect_links = True
        conv.mark_code = True
        md = conv.handle(str(main))
        # Replace html2text [code]...[/code] markers with standard fenced blocks
        md = re.sub(r"\[code\]\n?", "```\n", md)
        md = re.sub(r"\n?\[/code\]", "\n```", md)
    else:  # ponytail: stdlib fallback when html2text is absent
        md = main.get_text("\n", strip=False)

    body = clean_text(md)
    if h1 and not re.search(r"^#\s+", body, re.M):
        body = f"# {h1}\n\n{body}"

    return {
        "title": title or h1,
        "h1": h1,
        "source_url": canonical_url,
        "description": meta_desc,
        "breadcrumbs": breadcrumbs,
        "toc": toc,
        "body": body,
    }


def _yaml_escape(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def build_frontmatter(meta: dict[str, Any]) -> str:
    lines = ["---"]
    for key in (
        "title",
        "h1",
        "source_url",
        "domain",
        "locale",
        "section",
        "description",
    ):
        lines.append(f"{key}: {_yaml_escape(str(meta.get(key, '')))}")

    for list_key in ("breadcrumbs", "toc"):
        items = meta.get(list_key) or []
        if not items:
            lines.append(f"{list_key}: []")
        else:
            lines.append(f"{list_key}:")
            for item in items:
                lines.append(f"  - {_yaml_escape(str(item))}")

    for key in ("scraped_at", "extraction_method", "content_sha256"):
        lines.append(f"{key}: {_yaml_escape(str(meta.get(key, '')))}")
    lines.append("---")
    return "\n".join(lines) + "\n\n"


def atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}")
    tmp.write_text(content, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def write_normalized_document(
    *,
    url: str,
    raw_content: str,
    input_format: str,
    output_dir: Path,
    extraction_method: str,
    extra_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    target, path_meta = resolve_output_path(url, output_dir)
    if input_format == "html":
        parsed = extract_from_html(raw_content, url)
    else:
        body = clean_text(raw_content)
        h1_match = re.search(r"^#\s+(.+)$", body, re.M)
        h1 = h1_match.group(1).strip() if h1_match else target.stem.replace("-", " ").title()
        toc = [m.group(1).strip() for m in re.finditer(r"^#{2,3}\s+(.+)$", body, re.M)]
        parsed = {
            "title": h1,
            "h1": h1,
            "source_url": path_meta["canonical_url"],
            "description": "",
            "breadcrumbs": [],
            "toc": toc,
            "body": body,
        }

    if extra_meta:
        for k, v in extra_meta.items():
            if v:
                parsed[k] = v

    body = parsed["body"]
    content_sha256 = hashlib.sha256(body.encode("utf-8")).hexdigest()
    meta = {
        **path_meta,
        "title": parsed["title"],
        "h1": parsed["h1"],
        "source_url": parsed["source_url"],
        "description": parsed["description"],
        "breadcrumbs": parsed["breadcrumbs"],
        "toc": parsed["toc"],
        "scraped_at": utc_now(),
        "extraction_method": extraction_method,
        "content_sha256": content_sha256,
    }
    full_doc = build_frontmatter(meta) + body
    atomic_write_text(target, full_doc)

    return {
        "file": path_meta["rel_path"],
        "abs_path": str(target),
        "title": meta["title"],
        "h1": meta["h1"],
        "source_url": meta["source_url"],
        "domain": meta["domain"],
        "section": meta["section"],
        "status": "completed",
        "extraction_method": extraction_method,
        "bytes": len(full_doc.encode("utf-8")),
        "content_sha256": content_sha256,
        "scraped_at": meta["scraped_at"],
        "error": None,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Normalize HTML/Markdown into structured ADK Markdown.")
    parser.add_argument("--url", required=True, help="Canonical source URL")
    parser.add_argument("--output-dir", default="knowledge/scraped", help="Output root directory")
    parser.add_argument("--input-file", help="Path to raw HTML or Markdown file (defaults to stdin)")
    parser.add_argument("--input-format", choices=("html", "markdown"), default="html")
    parser.add_argument("--method", default="manual-normalize", help="Extraction method label")
    args = parser.parse_args()

    raw = Path(args.input_file).read_text(encoding="utf-8") if args.input_file else sys.stdin.read()
    record = write_normalized_document(
        url=args.url,
        raw_content=raw,
        input_format=args.input_format,
        output_dir=Path(args.output_dir),
        extraction_method=args.method,
    )
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
