# SPDX-FileComment: Static & Contrast Tests for fluid-css-tokens
# SPDX-FileType: SOURCE
# SPDX-FileCopyrightText: 2026 ZHENG Robert
# SPDX-License-Identifier: MIT

from __future__ import annotations

import math
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS_DIR = ROOT / "theme" / "fluid" / "assets" / "css"
TOKENS_CSS = CSS_DIR / "tokens.css"
LAYOUTS_CSS = CSS_DIR / "layouts.css"
FLUID_CSS = CSS_DIR / "fluid.css"


def strip_comments(text: str) -> str:
    return re.sub(r"/\*[\s\S]*?\*/", lambda m: "\n" * m.group(0).count("\n"), text)


def oklch_to_lin_srgb(L: float, C: float, h_deg: float) -> tuple[float, float, float]:
    h = math.radians(h_deg)
    a, b = C * math.cos(h), C * math.sin(h)
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = +4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bl = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return max(0.0, min(1.0, r)), max(0.0, min(1.0, g)), max(0.0, min(1.0, bl))


def contrast_ratio(c1: tuple[float, float, float], c2: tuple[float, float, float]) -> float:
    def lum(c: tuple[float, float, float]) -> float:
        r, g, b = oklch_to_lin_srgb(*c)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    l1, l2 = lum(c1), lum(c2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def parse_oklch(val: str) -> tuple[float, float, float, float] | None:
    m = re.match(
        r"^oklch\(\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)(?:\s*/\s*([0-9.]+))?\s*\)$",
        val.strip(),
    )
    if not m:
        return None
    return (
        float(m.group(1)),
        float(m.group(2)),
        float(m.group(3)),
        float(m.group(4)) if m.group(4) is not None else 1.0,
    )


def blend_over(
    fg: tuple[float, float, float, float], bg: tuple[float, float, float]
) -> tuple[float, float, float]:
    # Approximate alpha compositing in linear sRGB -> return pseudo-oklch via direct lum blend helper
    return (fg[0], fg[1], fg[2])


def composite_contrast(
    text: tuple[float, float, float],
    surface: tuple[float, float, float, float],
    backdrop: tuple[float, float, float],
) -> float:
    fr, fg, fb = oklch_to_lin_srgb(surface[0], surface[1], surface[2])
    br, bg, bb = oklch_to_lin_srgb(*backdrop)
    a = surface[3]
    sr, sg, sb = fr * a + br * (1 - a), fg * a + bg * (1 - a), fb * a + bb * (1 - a)
    tr, tg, tb = oklch_to_lin_srgb(*text)
    l1 = 0.2126 * tr + 0.7152 * tg + 0.0722 * tb
    l2 = 0.2126 * sr + 0.7152 * sg + 0.0722 * sb
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def extract_var_blocks(css: str, pattern: str) -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = {}
    for m in re.finditer(pattern, css):
        key = m.group(1)
        body = m.group(2)
        vals: dict[str, str] = {}
        for vm in re.finditer(r"(--[a-zA-Z0-9_-]+)\s*:\s*([^;]+);", body):
            vals[vm.group(1)] = " ".join(vm.group(2).split())
        out[key] = vals
    return out


def split_light_dark(val: str) -> tuple[str, str] | None:
    if not val.startswith("light-dark(") or not val.endswith(")"):
        return None
    inner = val[len("light-dark(") : -1]
    depth = 0
    for i, ch in enumerate(inner):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "," and depth == 0:
            return inner[:i].strip(), inner[i + 1 :].strip()
    return None


def resolve_color(val: str, mode: str) -> tuple[float, float, float, float]:
    ld = split_light_dark(val)
    if ld:
        val = ld[0] if mode == "light" else ld[1]
    parsed = parse_oklch(val)
    assert parsed is not None, f"Expected oklch() color, got {val!r}"
    return parsed


class TestFluidCssTokens(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tokens = strip_comments(TOKENS_CSS.read_text(encoding="utf-8"))
        cls.layouts = strip_comments(LAYOUTS_CSS.read_text(encoding="utf-8"))
        cls.fluid = strip_comments(FLUID_CSS.read_text(encoding="utf-8"))

    # fluid-css-tokens AC-1: Single light-dark() mapping on :root, no per-theme dark blocks
    def test_light_dark_single_mapping(self) -> None:
        for prop in (
            "--bg",
            "--bg-alt",
            "--bg-elevated",
            "--text",
            "--text-muted",
            "--border",
            "--shadow-color",
        ):
            self.assertRegex(
                self.tokens,
                rf"{re.escape(prop)}\s*:\s*light-dark\(",
                f"{prop} must use light-dark() on :root",
            )
            occurrences = re.findall(rf"^\s*{re.escape(prop)}\s*:", self.tokens, re.M)
            self.assertEqual(
                len(occurrences),
                1,
                f"{prop} should be mapped once on :root, found {len(occurrences)}",
            )
        self.assertNotRegex(self.tokens, r':root\[data-theme="[^"]+"\]\[data-mode="dark"\]')

    # fluid-css-tokens AC-2: Base tokens on :root, --font-weight-normal used, no rgba() in tokens.css
    def test_base_tokens_and_no_rgba(self) -> None:
        self.assertNotRegex(self.tokens, r"\brgba?\(")
        for token in (
            "--text-header",
            "--code-font-family",
            "--code-background",
            "--code-color",
            "--code-border",
            "--code-border-radius",
            "--code-text-shadow",
            "--code-box-shadow",
            "--color-success",
            "--color-warning",
            "--color-error",
        ):
            self.assertIn(f"{token}:", self.tokens, f"Missing base token {token}")
        self.assertIn("var(--font-weight-normal)", self.fluid)

    # fluid-css-tokens AC-3: WCAG 1.4.3 (>= 4.5:1) contrast for all 10 themes in light and dark mode
    def test_wcag_contrast_all_themes(self) -> None:
        self.assertNotIn("oklch(0.99 0 0)", self.fluid, "Use --color-on-* tokens instead of hardcoded white")
        themes = extract_var_blocks(self.tokens, r':root\[data-theme="([^"]+)"\]\s*\{([^}]+)\}')
        self.assertEqual(len(themes), 10)
        for name, t in themes.items():
            for mode in ("light", "dark"):
                bg = resolve_color(t[f"--color-bg-{mode}"], mode)[:3]
                p = resolve_color(t["--color-primary"], mode)
                ps = resolve_color(t["--color-primary-soft"], mode)
                pd = resolve_color(t["--color-primary-dark"], mode)
                on_p = resolve_color(t["--color-on-primary"], mode)[:3]
                on_ps = resolve_color(t["--color-on-primary-soft"], mode)[:3]
                on_pd = resolve_color(t["--color-on-primary-dark"], mode)[:3]
                acc_txt = resolve_color(t[f"--color-accent-text-{mode}"], mode)[:3]

                self.assertGreaterEqual(
                    composite_contrast(on_p, p, bg), 4.5, f"{name}/{mode} on-primary < 4.5"
                )
                self.assertGreaterEqual(
                    composite_contrast(on_ps, ps, bg), 4.5, f"{name}/{mode} on-primary-soft < 4.5"
                )
                self.assertGreaterEqual(
                    composite_contrast(on_pd, pd, bg), 4.5, f"{name}/{mode} on-primary-dark < 4.5"
                )
                self.assertGreaterEqual(
                    contrast_ratio(acc_txt, bg), 4.5, f"{name}/{mode} accent-text < 4.5"
                )

    # fluid-css-tokens AC-4: Forced Colors Mode support
    def test_forced_colors_support(self) -> None:
        self.assertRegex(self.fluid, r"@media\s*\(\s*forced-colors\s*:\s*active\s*\)")

    # fluid-css-tokens AC-5: Single .theme-preview-card base block and exact parity with tokens.css
    def test_preview_cards_match_tokens(self) -> None:
        base_cards = re.findall(r"(?<![.\w-])\.theme-preview-card\s*\{", self.fluid)
        self.assertEqual(len(base_cards), 1, f"Expected 1 .theme-preview-card block, got {len(base_cards)}")
        previews = extract_var_blocks(
            self.fluid, r'\.theme-preview-card\[data-theme-preview="([^"]+)"\]\s*\{([^}]+)\}'
        )
        themes = extract_var_blocks(self.tokens, r':root\[data-theme="([^"]+)"\]\s*\{([^}]+)\}')
        self.assertEqual(set(previews.keys()), set(themes.keys()))
        for name, pv in previews.items():
            tv = themes[name]
            t_primary = tv["--color-primary"]
            ld = split_light_dark(t_primary)
            if ld:
                t_primary = ld[0]
            self.assertEqual(pv["--preview-primary"], t_primary, f"{name} preview-primary drift")
            self.assertEqual(pv["--preview-bg"], tv["--color-bg-light"], f"{name} preview-bg drift")
            self.assertEqual(pv["--preview-text"], tv["--color-text-light"], f"{name} preview-text drift")
            self.assertEqual(pv["--preview-border"], tv["--color-border-light"], f"{name} preview-border drift")

    # fluid-css-tokens AC-6: Deduplication and mobile sidebar .is-active/.active parity
    def test_deduplication_and_mobile_active(self) -> None:
        self.assertNotRegex(self.fluid, r"@media\s*\(\s*min-width\s*:\s*1024px\s*\)")
        self.assertRegex(self.fluid, r"\.field-control\s*,\s*\.select-control\s*\{")
        self.assertRegex(self.fluid, r"\.gap-1\s*,\s*\.grid-gap-1\s*\{")
        self.assertRegex(self.fluid, r"\.success-msg\s*,\s*\.error-msg\s*,\s*\.info-msg\s*,\s*\.warning-msg\s*\{")
        self.assertRegex(self.fluid, r"\.sidebar\s+a:is\(\.is-active,\s*\.active\)")

    # fluid-css-tokens AC-7: Cascade layers declared and 100vh desktop override removed
    def test_cascade_layers_and_viewport(self) -> None:
        self.assertIn("@layer reset, tokens, base, layout, components, utilities;", self.tokens)
        self.assertIn("@layer tokens", self.tokens)
        self.assertIn("@layer layout", self.layouts)
        for layer in ("reset", "base", "components", "utilities"):
            self.assertIn(f"@layer {layer}", self.fluid)
        self.assertNotIn("100vh", self.layouts)

    # fluid-css-tokens AC-8: Typography units, line-height, text-wrap: balance, overflow guards, .table-wrapper
    def test_typography_and_overflow_guards(self) -> None:
        self.assertRegex(
            self.tokens,
            r"--font-size-root\s*:\s*clamp\(\s*1rem\s*,[^)]*1\.375rem\s*\)",
        )
        body = re.search(r"\bbody\s*\{([^}]*)\}", self.fluid)
        self.assertIsNotNone(body)
        self.assertRegex(body.group(1), r"line-height\s*:\s*1\.[456]\s*;")
        self.assertRegex(body.group(1), r"overflow-wrap\s*:\s*(break-word|anywhere)\s*;")
        self.assertRegex(self.fluid, r"h1\s*,[\s\S]*?h6\s*\{[^}]*text-wrap\s*:\s*balance")
        self.assertIn("minmax(min(250px, 100%), 1fr)", self.fluid)
        self.assertIn("minmax(min(320px, 100%), 1fr)", self.fluid)
        self.assertIn("min(300px, 100%)", self.fluid)
        self.assertRegex(self.fluid, r"\.table-wrapper\s*\{[^}]*overflow-x\s*:\s*auto")

    # fluid-css-tokens AC-9: All 3 CSS files have balanced braces with @layer nesting
    def test_no_unclosed_blocks_with_layers(self) -> None:
        for name, css in (("tokens", self.tokens), ("layouts", self.layouts), ("fluid", self.fluid)):
            depth = 0
            for ch in css:
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    self.assertGreaterEqual(depth, 0, f"Extra '}}' in {name}.css")
            self.assertEqual(depth, 0, f"Unclosed '{{' in {name}.css")


if __name__ == "__main__":
    unittest.main()
