# SPDX-FileComment: Smoke test: load all plugins and render one page
# SPDX-FileType: SOURCE
# SPDX-FileCopyrightText: 2026 ZHENG Robert
# SPDX-License-Identifier: MIT
"""Usage: smoke_plugins.py <gh_docs_bot binary> <plugin directory>

gh_docs_bot exits with 0 even if a plugin cannot be loaded, so the output is checked.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGINS = [
    "markdown", "html", "toc", "asciidoc", "search", "sitemap", "mermaid",
    "breadcrumb", "reading_time", "shortcode", "minify", "office", "info", "emoji",
]
MARKER = "Hello from the plugin smoke test."


# macos-support AC-2: all 14 plugins load and a Markdown page is rendered
# macos-support AC-3: the same check runs against an installed tree
def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    binary = Path(sys.argv[1]).resolve()
    plugin_dir = Path(sys.argv[2]).resolve()

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "docs").mkdir()
        (work / "docs" / "index.md").write_text(f"# Smoke Test\n\n{MARKER}\n", encoding="utf-8")
        config = work / "smoke.cfg"
        config.write_text(
            "[General]\n"
            f"template={ROOT}/theme/desktop/fluid_template.html\n"
            f"assets={ROOT}/theme/fluid/assets\n"
            f"output={work}/public\n"
            "base_path=/\n"
            "[plugins]\n"
            f"path={plugin_dir}\n"
            f"enabled={', '.join(PLUGINS)}\n",
            encoding="utf-8",
        )
        proc = subprocess.run(
            [str(binary), str(config), str(work / "docs")],
            capture_output=True, text=True, check=False, timeout=60,
        )
        loaded = sum(line.startswith("Loaded Plugin:") for line in proc.stdout.splitlines())
        page = work / "public" / "index.html"
        rendered = page.is_file() and MARKER in page.read_text(encoding="utf-8")

    print(f"exit={proc.returncode} loaded={loaded}/{len(PLUGINS)} rendered={rendered}")
    if proc.returncode == 0 and loaded == len(PLUGINS) and rendered:
        return 0
    print(proc.stdout, proc.stderr, sep="\n", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
