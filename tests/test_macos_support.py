# SPDX-FileComment: Static tests for macos-support
# SPDX-FileType: SOURCE
# SPDX-FileCopyrightText: 2026 ZHENG Robert
# SPDX-License-Identifier: MIT

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "macos-build.yml"


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


class TestMacosSupport(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cmake = read("CMakeLists.txt")

    # macos-support AC-1: Plugin suffix comes from CMake, no hardcoded .so in the core
    def test_plugin_suffix_from_cmake(self) -> None:
        self.assertIn('GHA_PLUGIN_SUFFIX="${CMAKE_SHARED_LIBRARY_SUFFIX}"', self.cmake)
        self.assertIn("GHA_PLUGIN_SUFFIX", read("src/core/site_builder.cpp"))
        for src in (ROOT / "src" / "core").glob("*.cpp"):
            code = re.sub(r"(?m)//.*$", "", src.read_text(encoding="utf-8"))
            self.assertNotRegex(code, r'\.so"', src.name)

    # macos-support AC-2: The smoke test is registered in CTest and covers every plugin target
    def test_smoke_test_covers_all_plugins(self) -> None:
        self.assertRegex(self.cmake, r"add_test\(NAME smoke_plugins\b")
        targets = set(re.findall(r"add_library\(plugin_(\w+) SHARED", self.cmake))
        block = re.search(r"PLUGINS = \[(.*?)\]", read("tests/smoke_plugins.py"), re.DOTALL)
        self.assertEqual(targets, set(re.findall(r'"(\w+)"', block.group(1))))

    # macos-support AC-3: Installed plugins find their libraries relative to themselves
    # macos-support AC-6: The install RPATH is limited to macOS
    def test_install_rpath_only_on_macos(self) -> None:
        self.assertEqual(self.cmake.count("CMAKE_INSTALL_RPATH"), 1)
        self.assertRegex(
            self.cmake,
            r'if\(APPLE\)\s+set\(CMAKE_INSTALL_RPATH "@loader_path/\.\./\.\./\$\{CMAKE_INSTALL_LIBDIR\}"\)\s+endif\(\)',
        )

    # macos-support AC-4: fluid.cfg has only relative paths, inputs exist from the repo root
    def test_fluid_cfg_paths_are_relative(self) -> None:
        paths = dict(re.findall(r"(?m)^(template|assets|output|path)=(.+)$", read("theme/fluid/fluid.cfg")))
        self.assertEqual(set(paths), {"template", "assets", "output", "path"})
        for key, value in paths.items():
            self.assertFalse(value.startswith(("/", "~")), f"{key} is absolute: {value}")
        self.assertTrue((ROOT / paths["template"]).is_file())
        self.assertTrue((ROOT / paths["assets"]).is_dir())

    # macos-support AC-5: macOS workflow on pull requests, least privilege, build + install checks
    def test_macos_workflow(self) -> None:
        workflow = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("pull_request:", workflow)
        self.assertRegex(workflow, r"runs-on: macos-")
        self.assertEqual(re.findall(r"(?m)^\s+([\w-]+: (?:read|write))$", workflow), ["contents: read"])
        for command in ("ctest --test-dir build", "unittest discover -s tests", "cmake --install build",
                        "tests/smoke_plugins.py"):
            self.assertIn(command, workflow)

    # macos-support AC-7: Docs describe the macOS build, the .so limitation note is gone
    def test_docs_updated(self) -> None:
        for rel in ("README.md", "docs/development/build.md",
                    "docs/architecture/arc42.md", "docs/architecture/arc42_en.md"):
            text = read(rel)
            self.assertIn("macOS", text, rel)
            self.assertIn(".dylib", text, rel)
            self.assertNotIn("currently expects `plugin_<name>.so`", text, rel)
            self.assertNotIn("site_builder.cpp:140", text, rel)


if __name__ == "__main__":
    unittest.main()
