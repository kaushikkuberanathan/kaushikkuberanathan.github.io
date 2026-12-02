#!/usr/bin/env python3
"""WCAG contrast for the portfolio theme tokens in index.html.

Reads :root, :root[data-theme="dark"], and the print reset. Exits 1 when a
required pair misses its ratio or the print block drifts from the light values.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "index.html"

# (foreground token, background token, minimum ratio, why it is required)
REQUIRED = [
    ("ink", "page", 4.5, "body text on the page"),
    ("ink", "card", 4.5, "body text on cards"),
    ("ink", "surface", 4.5, "body text on inset panels"),
    ("ink", "surface-cool", 4.5, "body text on cool panels"),
    ("ink", "code-bg", 4.5, "code text"),
    ("muted", "card", 4.5, "secondary text on cards"),
    ("muted", "surface", 4.5, "secondary text on inset panels"),
    ("muted", "surface-cool", 4.5, "secondary text on cool panels"),
    ("muted", "code-bg", 4.5, "secondary text near code"),
    ("muted", "green-soft", 4.5, "secondary text on green groups"),
    ("muted", "amber-soft", 4.5, "secondary text on amber groups"),
    ("muted", "red-soft", 4.5, "secondary text on red groups"),
    ("muted", "blue-soft", 4.5, "secondary text on blue groups"),
    ("muted", "purple-soft", 4.5, "secondary text on purple groups"),
    ("muted", "accent-soft", 4.5, "secondary text on accent fills"),
    ("ink-soft", "page", 4.5, "footer"),
    ("ink-soft", "gray-soft", 4.5, "gray pill"),
    ("accent", "card", 4.5, "links on cards"),
    ("accent", "surface", 4.5, "links on inset panels"),
    ("accent", "accent-soft", 4.5, "links on accent chips"),
    ("green", "green-soft", 4.5, "green pill"),
    ("green", "card", 4.5, "green text on cards"),
    ("amber", "amber-soft", 4.5, "amber pill"),
    ("amber", "card", 4.5, "amber text on cards"),
    ("red", "red-soft", 4.5, "red pill"),
    ("blue", "blue-soft", 4.5, "blue pill"),
    ("blue", "card", 4.5, "blue text on cards"),
    ("purple", "purple-soft", 4.5, "purple pill"),
    ("purple", "card", 4.5, "purple text on cards"),
    ("on-ink", "ink", 4.5, "label on primary button, active tab, tooltip"),
    ("on-fill", "green-fill", 4.5, "glyph on green chip"),
    ("on-fill", "amber-fill", 4.5, "glyph on amber chip"),
    ("on-fill", "red-fill", 4.5, "glyph on red chip"),
    ("on-fill", "blue-fill", 4.5, "glyph on blue chip"),
    ("on-fill", "purple-fill", 4.5, "glyph on purple chip"),
    ("on-fill", "accent-fill", 4.5, "glyph on accent chip"),
    ("on-fill", "linkedin", 4.5, "LinkedIn wordmark"),
    ("on-fill", "github", 4.5, "GitHub mark"),
    ("on-fill", "muted-fill", 4.5, "glyph on gray chip"),
    ("uf", "uf-soft", 4.5, "UF monogram"),
    ("accent", "page", 3.0, "focus ring on the page"),
    ("accent", "card", 3.0, "focus ring on a card"),
    ("green", "card", 3.0, "green callout bar"),
    ("amber", "card", 3.0, "amber callout bar"),
    ("red", "card", 3.0, "red callout bar"),
    ("blue", "card", 3.0, "blue callout bar"),
    ("purple", "card", 3.0, "purple callout bar"),
    ("muted-2", "card", 3.0, "dashed confidential underline"),
    ("muted-2", "code-bg", 3.0, "dashed underline inside code"),
]

# Hairline separators. Reported, not failed: the fill and shadow also separate
# the region. The theme toggle uses --toggle-border, which is required.
HAIRLINE = [
    ("border", "page", "card edge against the page"),
    ("border", "card", "card edge against the card fill"),
    ("border-strong", "card", "hover edge"),
]


def channel(value: float) -> float:
    value = value / 255
    if value <= 0.04045:
        return value / 12.92
    return ((value + 0.055) / 1.055) ** 2.4


def luminance(hex_color: str) -> float:
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join(ch * 2 for ch in hex_color)
    red = int(hex_color[0:2], 16)
    green = int(hex_color[2:4], 16)
    blue = int(hex_color[4:6], 16)
    return 0.2126 * channel(red) + 0.7152 * channel(green) + 0.0722 * channel(blue)


def contrast(foreground: str, background: str) -> float:
    lighter = max(luminance(foreground), luminance(background))
    darker = min(luminance(foreground), luminance(background))
    return (lighter + 0.05) / (darker + 0.05)


def extract_block(css: str, selector: str) -> str:
    match = re.search(re.escape(selector) + r"\s*\{", css)
    if not match:
        raise SystemExit(f"missing {selector}")
    start = match.end()
    depth = 1
    index = start
    while index < len(css) and depth:
        if css[index] == "{":
            depth += 1
        elif css[index] == "}":
            depth -= 1
        index += 1
    return css[start : index - 1]


def parse_props(block: str) -> dict[str, str]:
    props: dict[str, str] = {}
    for line in block.splitlines():
        found = re.match(r"\s*(--[\w-]+|color-scheme)\s*:\s*([^;]+);", line)
        if not found:
            continue
        value = found.group(2).split("/*", 1)[0].strip()
        props[found.group(1)] = value
    return props


def hex_of(props: dict[str, str], name: str) -> str:
    value = props.get(f"--{name}")
    if not value or not re.fullmatch(r"#[0-9a-fA-F]{3,8}", value):
        raise SystemExit(f"--{name} is not a hex color: {value!r}")
    return value


def main() -> int:
    css = HTML.read_text().split("<style>", 1)[1].split("</style>", 1)[0]
    light = parse_props(extract_block(css, ":root"))
    dark_only = parse_props(extract_block(css, ':root[data-theme="dark"]'))
    dark = {**light, **dark_only}

    print_css = css.split("/* print-light-palette", 1)[1]
    print_props = parse_props(print_css.split("}", 1)[0])
    drift = []
    for key, value in dark_only.items():
        if key not in print_props:
            drift.append(f"print reset missing {key}")
        elif print_props[key] != light.get(key):
            drift.append(f"print {key} is {print_props[key]!r}, light is {light.get(key)!r}")

    themes = {"light": light, "dark": dark}
    rows = []
    failures = list(drift)
    for theme_name, props in themes.items():
        for foreground, background, minimum, reason in REQUIRED:
            if foreground == "toggle-border":
                continue
            ratio = contrast(hex_of(props, foreground), hex_of(props, background))
            ok = ratio + 1e-9 >= minimum
            rows.append((theme_name, f"{foreground} on {background}", ratio, minimum, "pass" if ok else "FAIL", reason))
            if not ok:
                failures.append(f"{theme_name} {foreground} on {background} is {ratio:.2f}, need {minimum}")
        # The toggle's own edge. Dark uses the filled --ink button, so the
        # meaningful boundary there is on-ink on ink (already required).
        if theme_name == "light":
            ratio = contrast(hex_of(props, "toggle-border"), hex_of(props, "card"))
            ok = ratio + 1e-9 >= 3
            rows.append((theme_name, "toggle-border on card", ratio, 3.0, "pass" if ok else "FAIL", "theme button edge"))
            if not ok:
                failures.append(f"light toggle-border on card is {ratio:.2f}, need 3")
        else:
            ratio = contrast(hex_of(props, "border"), hex_of(props, "card"))
            ok = ratio + 1e-9 >= 3
            rows.append((theme_name, "border on card", ratio, 3.0, "pass" if ok else "FAIL", "control and card edge"))
            if not ok:
                failures.append(f"dark border on card is {ratio:.2f}, need 3")
            ratio = contrast(hex_of(props, "border"), hex_of(props, "page"))
            ok = ratio + 1e-9 >= 3
            rows.append((theme_name, "border on page", ratio, 3.0, "pass" if ok else "FAIL", "card edge against the page"))
            if not ok:
                failures.append(f"dark border on page is {ratio:.2f}, need 3")

    print("| Theme | Pair | Ratio | Need | Result | Where |")
    print("| --- | --- | ---: | ---: | --- | --- |")
    for theme_name, pair, ratio, minimum, result, reason in rows:
        print(f"| {theme_name} | {pair} | {ratio:.2f} | {minimum:.1f} | {result} | {reason} |")

    print("\nHairline separators (fill and shadow also separate these; not a failure):")
    print("| Theme | Pair | Ratio | Where |")
    print("| --- | --- | ---: | --- |")
    for theme_name, props in themes.items():
        for foreground, background, reason in HAIRLINE:
            if theme_name == "dark" and foreground == "border":
                continue
            ratio = contrast(hex_of(props, foreground), hex_of(props, background))
            print(f"| {theme_name} | {foreground} on {background} | {ratio:.2f} | {reason} |")

    if failures:
        print("\nFAILED", file=sys.stderr)
        for item in failures:
            print(f"- {item}", file=sys.stderr)
        return 1
    print(f"\n{len(rows)} required pairs passed. Print reset matches the light tokens.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
