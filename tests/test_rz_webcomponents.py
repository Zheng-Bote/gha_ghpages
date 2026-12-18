# SPDX-FileComment: Static & Syntax Tests for rz-*.js Web Components (rz-webcomponents-css-sync)
# SPDX-FileType: SOURCE
# SPDX-FileCopyrightText: 2026 ZHENG Robert
# SPDX-License-Identifier: MIT

from __future__ import annotations

import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JS_DIR = ROOT / "theme" / "fluid" / "assets" / "js"
ORIGIN_DOC = ROOT / "docs" / "notes" / "web-components-origin.md"

SVELTE_BUNDLES = (
    "rz-clock.js",
    "rz-datetime.js",
    "rz-fontsize.js",
    "rz-online.js",
    "rz-weather.js",
    "rz-environment.js",
)


def strip_css_comments(text: str) -> str:
    return re.sub(r"/\*[\s\S]*?\*/", "", text)


class TestRzWebComponents(unittest.TestCase):
    # rz-webcomponents-css-sync AC-1: Origin, missing Fluid sources, license note, and rebuild steps documented
    def test_origin_documentation_exists(self) -> None:
        self.assertTrue(ORIGIN_DOC.is_file(), f"Missing {ORIGIN_DOC}")
        text = ORIGIN_DOC.read_text(encoding="utf-8")
        self.assertIn("rz_wc-lib", text)
        self.assertIn("LGPL", text)
        for name in SVELTE_BUNDLES:
            self.assertIn(name, text, f"{name} not documented in {ORIGIN_DOC.name}")

    # rz-webcomponents-css-sync AC-2: 6 Svelte bundles have no dead token prefix, no stale CSS bugs, and pass node --check
    def test_bundles_cleaned_and_valid_js(self) -> None:
        node = shutil.which("node")
        self.assertIsNotNone(node, "node is required to syntax-check JS bundles")

        forbidden = (
            r"GLOBAL SHARED TOKENS",
            r"FLUID BLUE UI FRAMEWORK",
            r'color-mix\(\s*in\s+oklch\b',
            r"outline\s*:\s*none\b",
            r"border-collapse\s*:\s*collapse\b",
            r"oklch\(0\.99 0 0\)",
            r'"ui-monospace"',
            r"font-display\s*:\s*swap",
            r"img:empty",
            r"transition\s*:\s*all\s+var\(--transition-fast\)\s+ease",
            r"\.toggle-input\.svelte-[a-z0-9]+\s*\{\s*display\s*:\s*none",
            r"\.gallery\.svelte-[a-z0-9]+\s*\{\s*transform\s*:\s*translateY\(-2px\)",
        )

        for name in SVELTE_BUNDLES:
            path = JS_DIR / name
            self.assertTrue(path.is_file(), f"Missing bundle {name}")
            raw = path.read_text(encoding="utf-8")
            m = re.search(r'hash:"(svelte-[^"]+)",code:`([\s\S]*?)`\}', raw)
            self.assertIsNotNone(m, f"Missing Svelte CSS template literal in {name}")
            css = m.group(2)

            for pat in forbidden:
                self.assertNotRegex(css, pat, f"{name} still matches forbidden CSS pattern {pat}")

            # Verify balanced braces in embedded CSS
            stripped = strip_css_comments(css)
            depth = 0
            for ch in stripped:
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    self.assertGreaterEqual(depth, 0, f"Extra '}}' in embedded CSS of {name}")
            self.assertEqual(depth, 0, f"Unclosed '{{' in embedded CSS of {name}")

            # Verify valid ES module syntax via node --check
            proc = subprocess.run(
                [node, "--check", "--input-type=module"],
                input=raw,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(
                proc.returncode,
                0,
                f"node --check failed for {name}:\n{proc.stderr}",
            )

    # rz-webcomponents-css-sync AC-3: Unused copy files removed
    def test_unused_copy_files_removed(self) -> None:
        for name in ("rz-image-card copy.js", "rz-image-card copy 2.js"):
            self.assertFalse((JS_DIR / name).exists(), f"Unused copy still exists: {name}")


if __name__ == "__main__":
    unittest.main()
