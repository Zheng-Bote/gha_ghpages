# SPDX-FileComment: Static & Shell Tests for release-appimage-ci
# SPDX-FileType: SOURCE
# SPDX-FileCopyrightText: 2026 ZHENG Robert
# SPDX-License-Identifier: MIT

from __future__ import annotations

import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "release-appimage.yml"
SCRIPT = ROOT / "create_appimage.sh"
ACTION = ROOT / "action.yml"
ADR = ROOT / "docs" / "adr" / "0001-dynamische-release-version-in-action-yml.md"


class TestReleaseAppImageCi(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")
        cls.script = SCRIPT.read_text(encoding="utf-8")
        cls.action = ACTION.read_text(encoding="utf-8")

    # release-appimage-ci AC-1: Workflow triggers, runner, least-privilege permissions, artifact upload
    def test_workflow_triggers_and_permissions(self) -> None:
        self.assertTrue(WORKFLOW.is_file())
        self.assertIn("ubuntu-24.04", self.workflow)
        self.assertRegex(self.workflow, r"release:\s*\n\s*types:\s*\[published\]")
        self.assertIn("workflow_dispatch:", self.workflow)
        self.assertRegex(self.workflow, r"build:[\s\S]*?permissions:\s*\n\s*contents:\s*read")
        self.assertIn("actions/upload-artifact@v7", self.workflow)
        for asset in ("SSG_gh_docs_bot-x86_64.AppImage", "plugins.tar.gz", "SHA256SUMS"):
            self.assertIn(asset, self.workflow)

        ruby = shutil.which("ruby")
        if ruby:
            proc = subprocess.run(
                [ruby, "-ryaml", "-e", "YAML.safe_load(File.read(ARGV[0]))", str(WORKFLOW)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, f"Invalid YAML in {WORKFLOW.name}: {proc.stderr}")

    # release-appimage-ci AC-2: Publish job uploads assets on release event with --clobber
    def test_workflow_publish_job(self) -> None:
        self.assertRegex(
            self.workflow,
            r"publish:[\s\S]*?if:\s*github\.event_name\s*==\s*'release'[\s\S]*?contents:\s*write",
        )
        self.assertIn("gh release upload", self.workflow)
        self.assertIn("--clobber", self.workflow)
        self.assertIn('--repo "${GITHUB_REPOSITORY}"', self.workflow)

    # release-appimage-ci AC-3: Workflow runs ctest, Python unittest, and AppImage smoke test
    def test_workflow_runs_tests_and_smoke(self) -> None:
        self.assertIn("ctest --test-dir build --output-on-failure", self.workflow)
        self.assertIn("python3 -m unittest discover -s tests", self.workflow)
        self.assertIn("--appimage-extract", self.workflow)
        self.assertIn("AppRun", self.workflow)
        smoke_pos = self.workflow.find("Smoke-test extracted AppImage")
        upload_pos = self.workflow.find("Upload build artifacts")
        self.assertGreater(smoke_pos, 0)
        self.assertGreater(upload_pos, smoke_pos)

    # release-appimage-ci AC-4: create_appimage.sh syntax, no-FUSE, no Qt plugin, md4c-html, plugins.tar.gz
    def test_create_appimage_script(self) -> None:
        self.assertTrue(self.script.startswith("#!/usr/bin/env bash\n"))
        self.assertIn("set -euo pipefail", self.script)
        self.assertIn("APPIMAGE_EXTRACT_AND_RUN=1", self.script)
        self.assertIn("ARCH=x86_64", self.script)
        self.assertNotIn("linuxdeploy-plugin-qt", self.script)
        self.assertIn("libmd4c-html.so", self.script)
        self.assertIn("plugins.tar.gz", self.script)
        self.assertIn("$BUILD_DIR/tools", self.script)
        self.assertTrue(os.access(SCRIPT, os.X_OK), "create_appimage.sh must be executable")

        proc = subprocess.run(["bash", "-n", str(SCRIPT)], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, f"bash -n failed: {proc.stderr}")

    # release-appimage-ci AC-5: action.yml dynamic version resolution, allowlist, env passing, SHA256SUMS, ADR 0001
    def test_action_yml_version_resolution_and_adr(self) -> None:
        self.assertNotIn("v2.1.0", self.action)
        self.assertRegex(self.action, r"(?m)^  version:\s*$")
        self.assertIn("INPUT_VERSION: ${{ inputs.version }}", self.action)
        self.assertIn("ACTION_REF: ${{ github.action_ref }}", self.action)
        self.assertIn("releases/latest/download", self.action)
        self.assertIn("sha256sum -c SHA256SUMS", self.action)
        # Ensure no raw ${{ ... }} interpolation inside run: blocks
        run_blocks = re.findall(r"run:\s*\|\n((?:        .*\n|\n)+)", self.action)
        self.assertGreaterEqual(len(run_blocks), 3)
        for blk in run_blocks:
            self.assertNotIn("${{", blk, "Avoid direct ${{ }} interpolation inside bash run blocks")

        ruby = shutil.which("ruby")
        if ruby:
            proc = subprocess.run(
                [ruby, "-ryaml", "-e", "YAML.safe_load(File.read(ARGV[0]))", str(ACTION)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, f"Invalid YAML in {ACTION.name}: {proc.stderr}")

        # Exercise the version resolution script extracted from action.yml
        m = re.search(
            r"(if \[ -n \"\$\{INPUT_VERSION\}\" \]; then[\s\S]*?        fi\n\n        if \[ \"\$\{REL\}\"[\s\S]*?        fi)",
            self.action,
        )
        self.assertIsNotNone(m, "Could not locate version resolution block in action.yml")
        snippet = "\n".join(line[8:] if line.startswith("        ") else line for line in m.group(1).splitlines())
        cases = [
            ("", "v2.3.0", 0, "https://github.com/Zheng-Bote/gha_ghpages/releases/download/v2.3.0"),
            ("", "main", 0, "https://github.com/Zheng-Bote/gha_ghpages/releases/latest/download"),
            ("", "", 0, "https://github.com/Zheng-Bote/gha_ghpages/releases/latest/download"),
            ("v2.2.0", "main", 0, "https://github.com/Zheng-Bote/gha_ghpages/releases/download/v2.2.0"),
            ("latest", "v2.2.0", 0, "https://github.com/Zheng-Bote/gha_ghpages/releases/latest/download"),
            ("../evil", "main", 1, ""),
            ("v2.2.0;id", "main", 1, ""),
        ]
        for iv, ref, expected_rc, expected_url in cases:
            proc = subprocess.run(
                ["bash", "-euo", "pipefail", "-c", snippet + '\necho "$BASE_URL"'],
                env={"PATH": os.environ.get("PATH", ""), "INPUT_VERSION": iv, "ACTION_REF": ref},
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, expected_rc, f"Case ({iv!r}, {ref!r}) rc={proc.returncode}")
            if expected_rc == 0:
                self.assertEqual(proc.stdout.strip(), expected_url)

        self.assertTrue(ADR.is_file(), f"Missing ADR {ADR}")
        adr_text = ADR.read_text(encoding="utf-8")
        self.assertIn("constitution.md", adr_text)
        self.assertRegex(adr_text, r"status:\s*(proposed|accepted)")


if __name__ == "__main__":
    unittest.main()
