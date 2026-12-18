# SPDX-FileComment: Static CSS & Template Tests for fluid-css-fixes
# SPDX-FileType: SOURCE
# SPDX-FileCopyrightText: 2026 ZHENG Robert
# SPDX-License-Identifier: MIT

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS_DIR = ROOT / "theme" / "fluid" / "assets" / "css"
FLUID_CSS = CSS_DIR / "fluid.css"
LAYOUTS_CSS = CSS_DIR / "layouts.css"
TOKENS_CSS = CSS_DIR / "tokens.css"
TEMPLATE_HTML = ROOT / "theme" / "desktop" / "fluid_template.html"


def strip_css_comments(text: str) -> str:
    return re.sub(r"/\*[\s\S]*?\*/", lambda m: "\n" * m.group(0).count("\n"), text)


def extract_selectors(stripped_css: str) -> list[str]:
    """Extract selector headers (excluding @-rules) from comment-stripped CSS."""
    selectors: list[str] = []
    buf: list[str] = []
    in_string: str | None = None
    i = 0
    n = len(stripped_css)
    while i < n:
        ch = stripped_css[i]
        if in_string:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == in_string:
                in_string = None
            buf.append(ch)
        else:
            if ch in ('"', "'"):
                in_string = ch
                buf.append(ch)
            elif ch == "{":
                header = " ".join("".join(buf).split())
                if header and not header.startswith("@"):
                    selectors.append(header)
                buf = []
            elif ch in (";", "}"):
                buf = []
            else:
                buf.append(ch)
        i += 1
    return selectors


class TestFluidCssFixes(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.fluid_raw = FLUID_CSS.read_text(encoding="utf-8")
        cls.layouts_raw = LAYOUTS_CSS.read_text(encoding="utf-8")
        cls.tokens_raw = TOKENS_CSS.read_text(encoding="utf-8")
        cls.template_raw = TEMPLATE_HTML.read_text(encoding="utf-8")

        cls.fluid = strip_css_comments(cls.fluid_raw)
        cls.layouts = strip_css_comments(cls.layouts_raw)
        cls.tokens = strip_css_comments(cls.tokens_raw)

    # fluid-css-fixes AC-1: TOC link transition has no duplicate timing function and no 'all'
    def test_toc_link_transition_valid(self) -> None:
        m = re.search(
            r'ul\[class\^="toc-level-"\]\s+a\s*\{([^}]*)\}', self.fluid
        )
        self.assertIsNotNone(m, "Missing rule for ul[class^='toc-level-'] a")
        body = m.group(1)
        self.assertNotRegex(body, r"var\(--transition-fast\)\s+ease\b")
        self.assertNotRegex(body, r"transition\s*:\s*all\b")
        self.assertRegex(body, r"transition\s*:[^;]*color\s+var\(--transition-fast\)")
        self.assertRegex(body, r"transition\s*:[^;]*opacity\s+var\(--transition-fast\)")
        self.assertRegex(body, r"transition\s*:[^;]*transform\s+var\(--transition-fast\)")

    # fluid-css-fixes AC-2: No invalid @starting-style / font-display on html or img:empty::before
    def test_no_invalid_starting_style_or_img_empty(self) -> None:
        # font-display is only valid inside @font-face (none exist in fluid.css)
        self.assertNotIn("@font-face", self.fluid)
        self.assertNotIn("font-display", self.fluid)
        self.assertNotRegex(self.fluid, r"@starting-style\s*\{[\s\S]*?html\s*\{")
        self.assertNotIn("img:empty::before", self.fluid)
        self.assertNotIn("Image not available", self.fluid)

    # fluid-css-fixes AC-3: Gallery hover/cursor selectors target figure elements, not .gallery container
    def test_gallery_selectors_target_figure(self) -> None:
        sels = extract_selectors(self.fluid)
        for sel in sels:
            parts = [p.strip() for p in sel.split(",")]
            if ".gallery" in parts and ".gallery-2 figure" in parts:
                self.fail(f"Broken gallery selector found: {sel}")
            if ".gallery" in parts and ".gallery-2 figure:hover" in parts:
                self.fail(f"Broken gallery hover selector found: {sel}")
        self.assertRegex(
            self.fluid, r":is\(\.gallery,\s*\.gallery-2\)\s+figure\s*\{"
        )
        self.assertRegex(
            self.fluid, r":is\(\.gallery,\s*\.gallery-2\)\s+figure:hover\s*\{"
        )

    # fluid-css-fixes AC-4: Unquoted ui-monospace keyword and sane hr border
    def test_ui_monospace_and_hr_border(self) -> None:
        self.assertNotIn('"ui-monospace"', self.tokens)
        self.assertNotIn("'ui-monospace'", self.tokens)
        self.assertRegex(self.tokens, r"--code-font-family\s*:[^;]*\bui-monospace\b")

        self.assertNotIn("0.01em", self.layouts)
        m = re.search(r"\bhr\s*\{([^}]*)\}", self.layouts)
        self.assertIsNotNone(m, "Missing hr rule in layouts.css")
        body = m.group(1)
        self.assertRegex(body, r"border\s*:\s*0\s*;")
        self.assertRegex(
            body, r"border-block-start\s*:\s*1px\s+solid\s+var\(--border\)\s*;"
        )

    # fluid-css-fixes AC-5: TOC reset precedes level overrides and matrix border-left-width removed
    def test_toc_cascade_and_matrix_border(self) -> None:
        reset_match = re.search(
            r'ul\[class\^="toc-level-"\]\s*\{[^}]*padding-left\s*:\s*0', self.fluid
        )
        lvl2_match = re.search(r"ul\.toc-level-2\s*\{", self.fluid)
        self.assertIsNotNone(reset_match, "Missing TOC list reset")
        self.assertIsNotNone(lvl2_match, "Missing ul.toc-level-2 rule")
        self.assertLess(
            reset_match.start(),
            lvl2_match.start(),
            "ul[class^='toc-level-'] reset must appear before ul.toc-level-2",
        )
        lvl34_match = re.search(
            r"ul\.toc-level-3\s*,\s*ul\.toc-level-4\s*\{[^}]*padding-left\s*:",
            self.fluid,
        )
        self.assertIsNotNone(
            lvl34_match, "ul.toc-level-3, ul.toc-level-4 must match specificity (0,1,1)"
        )
        self.assertGreater(lvl34_match.start(), reset_match.start())

        matrix_match = re.search(
            r':root\[data-theme="matrix"\]\s+ul\.toc-level-2\s*\{([^}]*)\}',
            self.fluid,
        )
        self.assertIsNotNone(matrix_match)
        self.assertNotIn("border-left-width", matrix_match.group(1))

    # fluid-css-fixes AC-6: Footer border-bottom, mobile sidebar overflow/wrap, and table border-collapse
    def test_footer_sidebar_mobile_and_table_collapse(self) -> None:
        shared = re.search(
            r"\.site-header\s*,\s*\.site-footer\s*\{([^}]*)\}", self.layouts
        )
        self.assertIsNotNone(shared)
        self.assertNotIn("border-bottom", shared.group(1))
        self.assertRegex(
            self.layouts,
            r"\.site-header\s*\{[^}]*border-bottom\s*:\s*1px\s+solid\s+var\(--border\)",
        )

        mobile_start = re.search(
            r"@media\s*\(\s*max-width\s*:\s*899px\s*\)\s*\{",
            self.layouts,
        )
        self.assertIsNotNone(mobile_start)
        depth = 1
        idx = mobile_start.end()
        while idx < len(self.layouts) and depth > 0:
            if self.layouts[idx] == "{":
                depth += 1
            elif self.layouts[idx] == "}":
                depth -= 1
            idx += 1
        mobile_body = self.layouts[mobile_start.end() : idx - 1]
        sidebar_mobile = re.search(r"\.sidebar\s*\{([^}]*)\}", mobile_body)
        self.assertIsNotNone(sidebar_mobile)
        self.assertNotIn("overflow-y: hidden", sidebar_mobile.group(1))
        self.assertNotIn("white-space: nowrap", sidebar_mobile.group(1))

        table_match = re.search(r"\.table\s*\{([^}]*)\}", self.fluid)
        self.assertIsNotNone(table_match)
        self.assertRegex(table_match.group(1), r"border-collapse\s*:\s*separate")
        self.assertRegex(table_match.group(1), r"border-spacing\s*:\s*0\b")

    # fluid-css-fixes AC-7: Remove dead --mode-auto, sync color-scheme, update template meta/data-theme
    def test_color_scheme_sync_and_template_meta(self) -> None:
        self.assertNotIn("--mode-auto", self.tokens)
        self.assertRegex(
            self.tokens,
            r':root\[data-mode="light"\]\s*\{[^}]*color-scheme\s*:\s*light\b',
        )
        self.assertRegex(
            self.tokens,
            r':root\[data-mode="dark"\][^{]*\{[^}]*color-scheme\s*:\s*dark\b',
        )
        self.assertRegex(
            self.template_raw,
            r'<meta\s+name="color-scheme"\s+content="light dark"\s*/?>',
        )
        self.assertNotIn('data-theme="auto"', self.template_raw)
        self.assertIn('data-theme="blue2"', self.template_raw)

    # fluid-css-fixes AC-8: All color-mix() calls use 'in oklab' instead of 'in oklch'
    def test_color_mix_uses_oklab(self) -> None:
        self.assertNotRegex(self.fluid, r"color-mix\(\s*in\s+oklch\b")
        oklab_count = len(re.findall(r"color-mix\(\s*in\s+oklab\b", self.fluid))
        self.assertGreaterEqual(oklab_count, 9)

    # fluid-css-fixes AC-9: :focus-visible with outline/outline-offset and tooltip :focus-within
    def test_focus_visible_and_tooltip_keyboard(self) -> None:
        self.assertNotRegex(self.fluid, r"outline\s*:\s*none\b")
        for sel in (
            r"\.field-control:focus-visible",
            r"\.select-control:focus-visible",
            r"\.search-list\s+a:focus-visible",
        ):
            bodies = "\n".join(
                m.group(1) for m in re.finditer(sel + r"(?:\s*,[^{}]*)?\s*\{([^}]*)\}", self.fluid)
            )
            self.assertTrue(bodies, f"Missing focus-visible rule for {sel}")
            self.assertRegex(bodies, r"outline\s*:")
            self.assertRegex(bodies, r"outline-offset\s*:")
        self.assertRegex(
            self.fluid, r"\.tooltip:focus-within\s+\.tooltip-content"
        )

    # fluid-css-fixes AC-10: Accessible toggle input and minimum target sizes
    def test_toggle_accessible_and_target_sizes(self) -> None:
        self.assertNotRegex(
            self.fluid, r"\.toggle-input\s*\{[^}]*display\s*:\s*none"
        )
        self.assertRegex(
            self.fluid, r"\.visually-hidden[^{]*\{[^}]*clip-path\s*:\s*inset\(50%\)"
        )
        self.assertRegex(
            self.fluid, r"\.toggle-input:focus-visible\s*\+\s*\.toggle\s*\{[^}]*outline\s*:"
        )
        btn_icon = re.search(r"\.btn-icon\s*\{([^}]*)\}", self.fluid)
        self.assertIsNotNone(btn_icon)
        self.assertIn("min-inline-size", btn_icon.group(1))
        self.assertIn("min-block-size", btn_icon.group(1))

        page_btn = re.search(r"\.page-btn\s*\{([^}]*)\}", self.fluid)
        self.assertIsNotNone(page_btn)
        self.assertIn("min-inline-size", page_btn.group(1))
        self.assertIn("min-block-size", page_btn.group(1))

        toggle = re.search(r"\.toggle\s*\{([^}]*)\}", self.fluid)
        self.assertIsNotNone(toggle)
        self.assertRegex(toggle.group(1), r"(min-block-size|height)\s*:\s*1\.5rem")
        self.assertRegex(self.fluid, r"@media\s*\(\s*pointer\s*:\s*coarse\s*\)")

    # fluid-css-fixes AC-11: Decorative content alt text, prefers-reduced-motion, compositor sidebar hover
    def test_generated_content_and_reduced_motion(self) -> None:
        self.assertRegex(self.fluid, r'content\s*:\s*"» "\s*/\s*""\s*;')
        self.assertRegex(self.fluid, r'content\s*:\s*"> "\s*/\s*""\s*;')
        self.assertRegex(
            self.fluid,
            r"@media\s*\(\s*prefers-reduced-motion\s*:\s*no-preference\s*\)",
        )
        # Ensure @view-transition and scroll-behavior: smooth appear inside prefers-reduced-motion
        self.assertRegex(
            self.fluid,
            r"@media\s*\(\s*prefers-reduced-motion\s*:\s*no-preference\s*\)\s*\{[^}]*@view-transition",
        )
        self.assertRegex(
            self.fluid,
            r"@media\s*\(\s*prefers-reduced-motion\s*:\s*no-preference\s*\)\s*\{[\s\S]*?scroll-behavior\s*:\s*smooth",
        )
        sidebar_hover = re.search(
            r"\.sidebar\s+\.nav-list\s+li\s+a:hover\s*\{([^}]*)\}", self.fluid
        )
        self.assertIsNotNone(sidebar_hover)
        self.assertNotIn("padding-left", sidebar_hover.group(1))

    # fluid-css-fixes AC-12: Balanced braces/comments and no descendant space before ':' (minifier safety)
    def test_css_balance_and_minifier_safety(self) -> None:
        for path in (TOKENS_CSS, LAYOUTS_CSS, FLUID_CSS):
            raw = path.read_text(encoding="utf-8")
            self.assertEqual(
                raw.count("/*"), raw.count("*/"), f"Unclosed comment in {path.name}"
            )
            stripped = strip_css_comments(raw)
            depth = 0
            for ch in stripped:
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    self.assertGreaterEqual(depth, 0, f"Extra '}}' in {path.name}")
            self.assertEqual(depth, 0, f"Unclosed '{{' in {path.name}")

            for sel in extract_selectors(stripped):
                for part in sel.split(","):
                    part = part.strip()
                    self.assertNotRegex(
                        part,
                        r"[a-zA-Z0-9_\]\)\*]\s+:",
                        f"Minifier-unsafe descendant space before ':' in {path.name}: {part!r}",
                    )


if __name__ == "__main__":
    unittest.main()
