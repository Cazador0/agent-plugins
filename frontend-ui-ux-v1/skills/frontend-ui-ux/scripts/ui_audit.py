#!/usr/bin/env python3
"""
ui_audit.py — mechanical UI/accessibility/consistency checks.

Catches the boring, reliably-detectable defects so attention can go to judgment calls.
Stdlib only. Best-effort regex analysis: treat findings as leads, not verdicts.

Usage:
    python ui_audit.py <file-or-dir> [...]         # scan
    python ui_audit.py <paths> --json              # machine-readable
    python ui_audit.py <paths> --min-severity high # filter
    python ui_audit.py contrast "#ffffff" "#6b7280"
    python ui_audit.py contrast "oklch(0.55 0.19 262)" "white"

Handles .html .htm .jsx .tsx .js .ts .vue .svelte .astro .css .scss
"""
import sys, os, re, json, math, argparse

SEV = {"high": 3, "med": 2, "low": 1}
MARKUP_EXT = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro"}
SCRIPT_EXT = {".js", ".ts", ".jsx", ".tsx", ".vue", ".svelte", ".astro"}
STYLE_EXT = {".css", ".scss", ".sass", ".less"}
ALL_EXT = MARKUP_EXT | SCRIPT_EXT | STYLE_EXT
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".svelte-kit",
             "out", "coverage", "vendor", ".venv", "__pycache__", ".nuxt"}

findings = []


def add(sev, path, line, rule, msg, fix=""):
    findings.append({"severity": sev, "file": path, "line": line,
                     "rule": rule, "message": msg, "fix": fix})


# ---------------------------------------------------------------- color math

NAMED = {"white": (255, 255, 255), "black": (0, 0, 0), "red": (255, 0, 0),
         "transparent": None, "currentcolor": None, "inherit": None}


def srgb_to_linear(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def oklch_to_rgb(L, C, H):
    h = math.radians(H)
    a, b = C * math.cos(h), C * math.sin(h)
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = +4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bb = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s

    def enc(x):
        x = 12.92 * x if x <= 0.0031308 else 1.055 * (x ** (1 / 2.4)) - 0.055
        return max(0, min(255, round(x * 255)))
    return (enc(r), enc(g), enc(bb))


def parse_color(s):
    """Return (r,g,b) or None."""
    s = s.strip().lower()
    if s in NAMED:
        return NAMED[s]
    m = re.fullmatch(r"#([0-9a-f]{3,8})", s)
    if m:
        h = m.group(1)
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h[:3])
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.fullmatch(r"rgba?\(([^)]+)\)", s)
    if m:
        parts = re.split(r"[,\s/]+", m.group(1).strip())
        try:
            return tuple(int(round(float(p.rstrip('%')) * (2.55 if '%' in p else 1)))
                         for p in parts[:3])
        except ValueError:
            return None
    m = re.fullmatch(r"oklch\(([^)]+)\)", s)
    if m:
        parts = re.split(r"[,\s/]+", m.group(1).strip())
        try:
            L = float(parts[0].rstrip('%')) / (100 if '%' in parts[0] else 1)
            C = float(parts[1])
            H = float(parts[2].replace("deg", "")) if len(parts) > 2 else 0.0
            return oklch_to_rgb(L, C, H)
        except (ValueError, IndexError):
            return None
    m = re.fullmatch(r"hsla?\(([^)]+)\)", s)
    if m:
        parts = re.split(r"[,\s/]+", m.group(1).strip())
        try:
            h = float(parts[0].replace("deg", "")) / 360.0
            sat = float(parts[1].rstrip('%')) / 100.0
            li = float(parts[2].rstrip('%')) / 100.0
        except (ValueError, IndexError):
            return None
        def f(n):
            k = (n + h * 12) % 12
            a = sat * min(li, 1 - li)
            return li - a * max(-1, min(k - 3, 9 - k, 1))
        return tuple(round(f(n) * 255) for n in (0, 8, 4))
    return None


def contrast_ratio(c1, c2):
    def lum(c):
        r, g, b = (srgb_to_linear(x) for x in c)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    l1, l2 = lum(c1), lum(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def cmd_contrast(a, b):
    ca, cb = parse_color(a), parse_color(b)
    if not ca or not cb:
        print(f"Could not parse: {a if not ca else b}")
        return 2
    r = contrast_ratio(ca, cb)
    print(f"{a}  vs  {b}")
    print(f"  rgb{ca} vs rgb{cb}")
    print(f"  contrast ratio: {r:.2f}:1\n")
    for label, need in (("Body text (AA 4.5:1)", 4.5),
                        ("Large text (AA 3:1)", 3.0),
                        ("UI / borders / focus (3:1)", 3.0),
                        ("Body text (AAA 7:1)", 7.0)):
        print(f"  {'PASS' if r >= need else 'FAIL'}  {label}")
    return 0 if r >= 4.5 else 1


# ---------------------------------------------------------------- scanning

def strip_comments(text, ext):
    if ext in STYLE_EXT:
        return re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    return text


def scan_markup(path, text, lines):
    # 1. images without alt
    for m in re.finditer(r"<img\b((?:[^>\"']|\"[^\"]*\"|'[^']*')*)>", text, re.I):
        if not re.search(r"\balt\s*=", m.group(1), re.I):
            add("high", path, lineno(text, m.start()), "img-alt",
                "<img> without alt attribute",
                'Add descriptive alt, or alt="" if purely decorative.')

    # 2. click handlers on non-interactive elements
    for m in re.finditer(
            r"<(div|span|li|td|p|section)\b((?:[^>\"']|\"[^\"]*\"|'[^']*')*)>", text, re.I):
        attrs = m.group(2)
        if re.search(r"\b(onClick|on:click|@click|v-on:click|\(click\))\s*=", attrs):
            if not re.search(r"\brole\s*=", attrs) or not re.search(r"\btabindex\s*=", attrs, re.I):
                add("high", path, lineno(text, m.start()), "div-as-button",
                    f"<{m.group(1)}> has a click handler but is not keyboard-operable",
                    "Use <button>. If you truly cannot, add role, tabindex=0, and an Enter/Space handler.")

    # 3. anchors used as buttons
    for m in re.finditer(r"<a\b((?:[^>\"']|\"[^\"]*\"|'[^']*')*)>", text, re.I):
        attrs = m.group(1)
        has_click = re.search(r"\b(onClick|on:click|@click|\(click\))\s*=", attrs)
        href = re.search(r"href\s*=\s*[\"']([^\"']*)[\"']", attrs, re.I)
        if has_click and (not href or href.group(1).strip() in ("#", "", "javascript:void(0)")):
            add("med", path, lineno(text, m.start()), "anchor-as-button",
                "<a> with a click handler and no real href",
                "Use <button> for actions; <a href> is for navigation (Space vs Enter differ).")
        if href and href.group(1).strip():
            if re.search(r"target\s*=\s*[\"']_blank[\"']", attrs, re.I) and \
               not re.search(r"rel\s*=\s*[\"'][^\"']*noopener", attrs, re.I):
                add("med", path, lineno(text, m.start()), "blank-noopener",
                    'target="_blank" without rel="noopener noreferrer"',
                    'Add rel="noopener noreferrer".')

    # 4. positive tabindex
    for m in re.finditer(r"tabindex\s*=\s*[\"']?\s*([1-9]\d*)", text, re.I):
        add("high", path, lineno(text, m.start()), "positive-tabindex",
            f"tabindex={m.group(1)} overrides the natural focus order globally",
            "Use tabindex='0' (focusable in order) or '-1' (programmatic only).")

    # 5. inputs without a label association
    for m in re.finditer(r"<(input|select|textarea)\b((?:[^>\"']|\"[^\"]*\"|'[^']*')*)>", text, re.I):
        attrs = m.group(2)
        t = re.search(r"type\s*=\s*[\"']([^\"']+)", attrs, re.I)
        if t and t.group(1).lower() in ("hidden", "submit", "button", "reset", "image"):
            continue
        idm = re.search(r"\bid\s*=\s*[\"']([^\"']+)", attrs, re.I)
        labelled = (re.search(r"aria-label(ledby)?\s*=", attrs, re.I)
                    or (idm and re.search(r"for\s*=\s*[\"']" + re.escape(idm.group(1)) + r"[\"']", text, re.I))
                    or re.search(r"\btitle\s*=", attrs, re.I))
        if not labelled:
            add("high", path, lineno(text, m.start()), "input-label",
                f"<{m.group(1)}> has no associated label",
                "Add <label for=id>, wrap it in a <label>, or set aria-label.")
        if re.search(r"placeholder\s*=", attrs, re.I) and not re.search(r"aria-label|<label", attrs, re.I) and not idm:
            add("med", path, lineno(text, m.start()), "placeholder-as-label",
                "Placeholder may be standing in for a label",
                "Placeholders vanish on input and fail contrast — use a visible label.")

    # 6. buttons with no accessible name
    for m in re.finditer(r"<button\b((?:[^>\"']|\"[^\"]*\"|'[^']*')*)>(.*?)</button>", text, re.I | re.S):
        attrs, inner = m.group(1), m.group(2)
        txt = re.sub(r"<[^>]+>", "", inner)
        txt = re.sub(r"\{[^}]*\}", "", txt).strip()
        if not txt and not re.search(r"aria-label(ledby)?\s*=|title\s*=", attrs, re.I):
            add("high", path, lineno(text, m.start()), "button-name",
                "Icon-only <button> with no accessible name",
                'Add aria-label="…" (and usually a tooltip).')
        if re.search(r"<form|useActionState|onSubmit", text, re.I) and \
           not re.search(r"\btype\s*=", attrs, re.I):
            add("low", path, lineno(text, m.start()), "button-type",
                "<button> in a form without an explicit type (defaults to submit)",
                'Add type="button" unless it should submit.')

    # 7. html lang / viewport
    if re.search(r"<html\b", text, re.I) and not re.search(r"<html[^>]*\blang\s*=", text, re.I):
        add("high", path, 1, "html-lang", "<html> without a lang attribute",
            'Add lang="en" (or the correct language).')
    for m in re.finditer(r"<meta[^>]*name\s*=\s*[\"']viewport[\"'][^>]*>", text, re.I):
        if re.search(r"user-scalable\s*=\s*no|maximum-scale\s*=\s*1", m.group(0), re.I):
            add("high", path, lineno(text, m.start()), "no-zoom",
                "Viewport meta disables pinch zoom",
                "Remove user-scalable=no / maximum-scale — it fails WCAG 1.4.4.")

    # 8. heading structure
    hs = [(int(m.group(1)), lineno(text, m.start()))
          for m in re.finditer(r"<h([1-6])\b", text, re.I)]
    if hs:
        h1 = [h for h in hs if h[0] == 1]
        if len(h1) > 1:
            add("med", path, h1[1][1], "multiple-h1",
                f"{len(h1)} <h1> elements in one file", "Use exactly one <h1> per page.")
        prev = None
        for lvl, ln in hs:
            if prev is not None and lvl > prev + 1:
                add("med", path, ln, "heading-skip",
                    f"Heading jumps from h{prev} to h{lvl}",
                    "Don't skip levels — screen-reader users navigate by them.")
            prev = lvl

    # 9. emoji used where an icon belongs
    for m in re.finditer(r"[\U0001F300-\U0001FAFF☀-➿]", text):
        ln = lineno(text, m.start())
        if not any(f["line"] == ln and f["rule"] == "emoji-icon" and f["file"] == path
                   for f in findings):
            add("low", path, ln, "emoji-icon",
                "Emoji in markup — renders differently per platform and reads as unfinished",
                "Use a real icon set (Lucide, Phosphor, Radix Icons) at a consistent stroke weight.")

    # 10. images without dimensions -> CLS
    for m in re.finditer(r"<img\b((?:[^>\"']|\"[^\"]*\"|'[^']*')*)>", text, re.I):
        a = m.group(1)
        if not (re.search(r"\bwidth\s*=", a, re.I) and re.search(r"\bheight\s*=", a, re.I)) \
           and not re.search(r"aspect-ratio", a, re.I):
            add("med", path, lineno(text, m.start()), "img-dimensions",
                "<img> without width/height — causes layout shift (CLS)",
                "Set width and height attributes, or aspect-ratio in CSS.")


def scan_styles(path, text, lines):
    # focus outline removed
    for m in re.finditer(r"outline\s*:\s*(none|0)\b", text, re.I):
        ln = lineno(text, m.start())
        window = text[max(0, m.start() - 400): m.start() + 600]
        if not re.search(r":focus-visible|outline-offset|box-shadow", window, re.I):
            add("high", path, ln, "focus-removed",
                "outline removed with no visible replacement",
                "Keep a :focus-visible ring with >=3:1 contrast and outline-offset.")

    # animating layout properties
    for m in re.finditer(r"transition\s*:\s*([^;{}]+)[;}]", text, re.I):
        props = m.group(1)
        bad = [p for p in ("width", "height", "top", "left", "right", "bottom",
                           "margin", "padding")
               if re.search(r"\b" + p + r"\b", props)]
        if bad and not re.search(r"\ball\b", props):
            add("med", path, lineno(text, m.start()), "layout-animation",
                f"transition animates layout property: {', '.join(bad)}",
                "Animate transform and opacity instead — layout properties force reflow each frame.")
        if re.search(r"\ball\b", props):
            add("low", path, lineno(text, m.start()), "transition-all",
                "transition: all — animates properties you did not intend",
                "List the properties explicitly.")

    # reduced motion
    if re.search(r"@keyframes|animation\s*:|transition\s*:", text, re.I) and \
       not re.search(r"prefers-reduced-motion", text, re.I):
        add("med", path, 1, "reduced-motion",
            "Animations present but no prefers-reduced-motion block",
            "Add @media (prefers-reduced-motion: reduce) to disable or reduce motion.")

    # font-size below 16px on inputs
    for m in re.finditer(r"(input|textarea|select)[^{}]*\{[^}]*font-size\s*:\s*([\d.]+)px", text, re.I):
        if float(m.group(2)) < 16:
            add("med", path, lineno(text, m.start()), "input-font-size",
                f"Input font-size {m.group(2)}px — iOS zooms the page when it is under 16px",
                "Use 16px (1rem) minimum on form controls.")

    # !important overuse
    n = len(re.findall(r"!important", text, re.I))
    if n >= 5:
        add("low", path, 1, "important-overuse",
            f"{n} uses of !important — usually a specificity architecture problem",
            "Use @layer to make override order explicit instead.")

    # same-rule color/background contrast
    for m in re.finditer(r"\{([^{}]*)\}", text):
        block = m.group(1)
        fg = re.search(r"(?<!-)\bcolor\s*:\s*([^;]+);", block, re.I)
        bg = re.search(r"\bbackground(?:-color)?\s*:\s*([^;]+);", block, re.I)
        if fg and bg:
            c1, c2 = parse_color(fg.group(1)), parse_color(bg.group(1).split()[0])
            if c1 and c2:
                r = contrast_ratio(c1, c2)
                if r < 4.5:
                    add("high" if r < 3 else "med", path, lineno(text, m.start()), "contrast",
                        f"Contrast {r:.2f}:1 between {fg.group(1).strip()} and {bg.group(1).strip()}",
                        "Body text needs 4.5:1; large text and UI borders need 3:1.")


def scan_consistency(path, text, lines):
    """Design-system drift: raw values where tokens should be."""
    hexes = re.findall(r"#[0-9a-fA-F]{3,8}\b", text)
    uniq = {h.lower() for h in hexes}
    if len(uniq) > 12:
        add("med", path, 1, "color-drift",
            f"{len(uniq)} distinct hardcoded colors in one file",
            "Define semantic color tokens (--surface, --text-muted, --accent) and consume those.")

    px = [int(m.group(1)) for m in re.finditer(r"(?<![\w.#-])(\d{1,3})px\b", text)]
    offscale = [p for p in px if p > 2 and p % 4 != 0]
    if len(offscale) >= 6:
        vals = sorted({p for p in offscale})[:10]
        add("low", path, 1, "spacing-drift",
            f"{len(offscale)} px values off a 4px scale (e.g. {', '.join(str(v) + 'px' for v in vals)})",
            "Snap spacing to one 4px-based ramp so rhythm stays consistent.")

    # arbitrary Tailwind values
    arb = re.findall(r"\b(?:w|h|p|m|gap|text|top|left|rounded)-\[[^\]]+\]", text)
    if len(arb) >= 8:
        add("low", path, 1, "tailwind-arbitrary",
            f"{len(arb)} arbitrary Tailwind values — the scale may be wrong",
            "Add the values to @theme as tokens instead of escaping the scale repeatedly.")


def lineno(text, idx):
    return text.count("\n", 0, idx) + 1


def scan_file(path):
    ext = os.path.splitext(path)[1].lower()
    if ext not in ALL_EXT:
        return
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            raw = f.read()
    except OSError:
        return
    text = strip_comments(raw, ext)
    lines = text.splitlines()
    if ext in MARKUP_EXT:
        scan_markup(path, text, lines)
    if ext in STYLE_EXT or ext in MARKUP_EXT:
        scan_styles(path, text, lines)
    scan_consistency(path, text, lines)


def walk(targets):
    for t in targets:
        if os.path.isfile(t):
            scan_file(t)
        else:
            for root, dirs, files in os.walk(t):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
                for f in files:
                    scan_file(os.path.join(root, f))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "contrast":
        if len(sys.argv) < 4:
            print("usage: ui_audit.py contrast <foreground> <background>")
            return 2
        return cmd_contrast(sys.argv[2], sys.argv[3])

    ap = argparse.ArgumentParser(description="Mechanical UI/a11y/consistency audit.")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--min-severity", choices=["low", "med", "high"], default="low")
    args = ap.parse_args()

    walk(args.paths)
    keep = [f for f in findings if SEV[f["severity"]] >= SEV[args.min_severity]]
    keep.sort(key=lambda f: (-SEV[f["severity"]], f["file"], f["line"]))

    if args.json:
        print(json.dumps({"findings": keep, "count": len(keep)}, indent=2))
        return 1 if any(f["severity"] == "high" for f in keep) else 0

    if not keep:
        print("No mechanical issues found. Now do the parts a script can't: "
              "tab through it, check 320px and 200% zoom, and look at it rendered.")
        return 0

    counts = {s: sum(1 for f in keep if f["severity"] == s) for s in ("high", "med", "low")}
    print(f"\n{len(keep)} finding(s): {counts['high']} high, {counts['med']} medium, {counts['low']} low\n")
    cur = None
    for f in keep:
        if f["file"] != cur:
            cur = f["file"]
            print(f"\n\033[1m{cur}\033[0m")
        tag = {"high": "HIGH", "med": "MED ", "low": "LOW "}[f["severity"]]
        print(f"  {tag}  L{f['line']:<5} [{f['rule']}] {f['message']}")
        if f["fix"]:
            print(f"        -> {f['fix']}")
    print("\nA clean run is a floor, not a pass. Still required: keyboard pass, "
          "320px and 200% zoom, dark mode, and looking at it rendered.")
    return 1 if counts["high"] else 0


if __name__ == "__main__":
    sys.exit(main())
