# SPDX-FileComment: Static CMake FetchContent Pinning & Compatibility Tests
# SPDX-FileType: SOURCE
# SPDX-FileCopyrightText: 2026 ZHENG Robert
# SPDX-License-Identifier: MIT

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CMAKE_LISTS = ROOT / "CMakeLists.txt"
DESIGN_DOC = ROOT / "docs" / "archive" / "design" / "cmake-4-compat.md"


def strip_cmake_comments(text: str) -> str:
    return "\n".join(line.split("#", 1)[0] for line in text.splitlines())


def parse_fetchcontent(cmake_text: str) -> dict[str, str]:
    deps: dict[str, str] = {}
    for m in re.finditer(
        r"FetchContent_Declare\s*\(([\s\S]*?)\)", cmake_text, re.IGNORECASE
    ):
        tokens = m.group(1).split()
        if not tokens:
            continue
        name = tokens[0]
        tag = ""
        for idx, tok in enumerate(tokens):
            if tok == "GIT_TAG" and idx + 1 < len(tokens):
                tag = tokens[idx + 1]
                break
        deps[name] = tag
    return deps


class TestCmake4Compat(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cmake_raw = CMAKE_LISTS.read_text(encoding="utf-8")
        cls.cmake = strip_cmake_comments(cls.cmake_raw)
        cls.deps = parse_fetchcontent(cls.cmake)
        cls.design = DESIGN_DOC.read_text(encoding="utf-8")

    # cmake-4-compat AC-1: All FetchContent GIT_TAGs are pinned to release tags or 40-char SHAs
    def test_fetchcontent_tags_pinned(self) -> None:
        self.assertGreater(len(self.deps), 0, "No FetchContent_Declare blocks found")
        moving_branches = {"master", "main", "develop", "dev", "HEAD", ""}
        sha_or_tag = re.compile(
            r"^([0-9a-f]{40}|v?\d+\.\d+(\.\d+)?([+\-][0-9A-Za-z.\-]+)?|release-\d+\.\d+(\.\d+)?)$"
        )
        for name, tag in self.deps.items():
            self.assertNotIn(
                tag, moving_branches, f"{name} uses moving branch/empty GIT_TAG: {tag!r}"
            )
            self.assertRegex(
                tag, sha_or_tag, f"{name} GIT_TAG does not look like a pinned tag/SHA: {tag!r}"
            )

    # cmake-4-compat AC-2: nlohmann_json >= v3.12.0, unused miniz removed, no CMAKE_POLICY_VERSION_MINIMUM
    def test_nlohmann_updated_miniz_removed_no_policy_hack(self) -> None:
        self.assertIn("nlohmann_json", self.deps)
        tag = self.deps["nlohmann_json"]
        m = re.match(r"^v(\d+)\.(\d+)\.(\d+)$", tag)
        self.assertIsNotNone(m, f"Unexpected nlohmann_json tag format: {tag}")
        version = tuple(int(g) for g in m.groups())
        self.assertGreaterEqual(version, (3, 12, 0))

        self.assertNotIn("miniz", self.deps, "Unused miniz FetchContent must be removed")
        self.assertNotRegex(self.cmake, r"FetchContent_MakeAvailable\s*\(\s*miniz\s*\)")
        self.assertNotIn("CMAKE_POLICY_VERSION_MINIMUM", self.cmake)

    # cmake-4-compat AC-3: All remaining dependencies are documented with MIT license in Tech Spec
    def test_dependency_licenses_documented(self) -> None:
        for name, tag in self.deps.items():
            self.assertIn(f"`{name}`", self.design, f"Missing {name} in Tech Spec")
            self.assertIn(f"`{tag}`", self.design, f"Missing tag {tag} for {name} in Tech Spec")
        mit_rows = re.findall(r"\|\s*MIT\s*\|", self.design)
        self.assertGreaterEqual(len(mit_rows), len(self.deps))

    # cmake-4-compat AC-4: CMakeLists enforces CMake >= 3.23 and C++23
    def test_cmake_cxx23_and_min_version(self) -> None:
        self.assertRegex(self.cmake, r"cmake_minimum_required\s*\(\s*VERSION\s+3\.23\b")
        self.assertRegex(self.cmake, r"set\s*\(\s*CMAKE_CXX_STANDARD\s+23\s*\)")

    # cmake-4-compat AC-5: Dependency list matches the 5 expected MIT-licensed libraries
    def test_cmake_deps_suite_registered(self) -> None:
        self.assertEqual(
            set(self.deps.keys()),
            {"nlohmann_json", "md4c", "inifile-cpp", "pugixml", "libzip"},
        )


if __name__ == "__main__":
    unittest.main()
