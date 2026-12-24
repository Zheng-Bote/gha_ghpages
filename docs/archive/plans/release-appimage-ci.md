<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [feature: release-appimage-ci
status: archived
archive-after:
release: 2.2.2](#feature-release-appimage-ci%0Astatus-archived%0Aarchive-after%0Arelease-222)
- [Plan — CI: Linux x86_64 AppImage & `plugins.tar.gz` bauen + dynamische `action.yml`-Version (`release-appimage-ci`)](#plan--ci-linux-x86_64-appimage--pluginstargz-bauen--dynamische-actionyml-version-release-appimage-ci)
  - [Tasks](#tasks)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: release-appimage-ci
status: archived
archive-after:
release: 2.2.2
---

# Plan — CI: Linux x86_64 AppImage & `plugins.tar.gz` bauen + dynamische `action.yml`-Version (`release-appimage-ci`)

Reihenfolge der Umsetzung auf Branch `feature/release-appimage-ci` (Issue #11).

## Tasks

- [x] AC-5 ADR-Entwurf `docs/adr/0001-dynamische-release-version-in-action-yml.md` (`status: proposed`) anlegen.
- [x] AC-4 `create_appimage.sh` aktualisieren (`#!/usr/bin/env bash`, `set -euo pipefail`, `SKIP_BUILD`, `APPIMAGE_EXTRACT_AND_RUN=1`, `ARCH=x86_64`, kein Qt-Plugin, `libmd4c-html`, `plugins.tar.gz`, `$BUILD_DIR/tools/`).
- [x] AC-5 `action.yml` auf optionales Input `version`, `env:`-Übergabe, 3-Stufen-Auflösung (`inputs.version` → `github.action_ref` `v*` → `latest`), Allowlist-Prüfung, `curl -fsSL` und `SHA256SUMS`-Verifikation umstellen.
- [x] AC-1 `.github/workflows/release-appimage.yml` mit `build`-Job (`ubuntu-24.04`, `contents: read`, Artifact-Upload) anlegen.
- [x] AC-2 `publish`-Job (`contents: write`, `gh release upload --clobber`) in `.github/workflows/release-appimage.yml` ergänzen.
- [x] AC-3 `ctest`, `python3 -m unittest discover -s tests` und AppImage-Smoke-Test im `build`-Job verankern.
- [x] AC-5 Statische Tests in `tests/test_release_appimage.py` anlegen und `bash -n`, `unittest`, `sdd lint` und `sdd gate pre-merge` ausführen.
