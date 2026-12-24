<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.2](#release-222)
- [Tech Spec — CI: Linux x86_64 AppImage & `plugins.tar.gz` bauen + dynamische `action.yml`-Version (`release-appimage-ci`)](#tech-spec--ci-linux-x86_64-appimage--pluginstargz-bauen--dynamische-actionyml-version-release-appimage-ci)
  - [Architektur](#architektur)
    - [Workflow-Aufteilung (`.github/workflows/release-appimage.yml`)](#workflow-aufteilung-githubworkflowsrelease-appimageyml)
    - [`create_appimage.sh`](#create_appimagesh)
    - [`action.yml`](#actionyml)
  - [Schnittstellen](#schnittstellen)
  - [Datenmodell](#datenmodell)
  - [Umsetzung der Akzeptanzkriterien](#umsetzung-der-akzeptanzkriterien)
  - [Sicherheit](#sicherheit)
  - [Offene Punkte](#offene-punkte)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: release-appimage-ci
status: archived
archive-after:
touches:
  - .github/workflows/release-appimage.yml
  - create_appimage.sh
  - action.yml
  - docs/adr/**
  - tests/**
release: 2.2.2
---

# Tech Spec — CI: Linux x86_64 AppImage & `plugins.tar.gz` bauen + dynamische `action.yml`-Version (`release-appimage-ci`)

Setzt das PRD `docs/prd/release-appimage-ci.md` (Issue #11) um. Siehe auch `docs/adr/0001-dynamische-release-version-in-action-yml.md`.

## Architektur

Betroffen ist ausschließlich die Schicht **Packaging & Automation** (`.github/workflows/release-appimage.yml`, `create_appimage.sh`, `action.yml`), das ADR-Verzeichnis (`docs/adr/`) und `tests/test_release_appimage.py`.

### Workflow-Aufteilung (`.github/workflows/release-appimage.yml`)

- **Job `build`** (`runs-on: ubuntu-24.04`, `permissions: { contents: read }`):
  1. Checkout (`actions/checkout@v4`).
  2. Build-Abhängigkeiten installieren (`cmake`, `build-essential`, `libcurl4-openssl-dev`, `file`, `curl`, `python3`, `libfuse2t64` nicht nötig dank `APPIMAGE_EXTRACT_AND_RUN=1`).
  3. `cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr -DBUILD_TESTING=ON` + `cmake --build build --parallel`.
  4. `ctest --test-dir build --output-on-failure` und `python3 -m unittest discover -s tests`.
  5. `SKIP_BUILD=1 ./create_appimage.sh` (baut AppDir, `SSG_gh_docs_bot-x86_64.AppImage` und `plugins.tar.gz` ohne doppeltes Kompilieren).
  6. `sha256sum SSG_gh_docs_bot-x86_64.AppImage plugins.tar.gz > SHA256SUMS`.
  7. Smoke-Test in `/tmp/smoke`: AppImage extrahieren (`--appimage-extract`), `plugins.tar.gz` entpacken, minimale `test.md` mit `config.cfg` und `AppRun` rendern, prüfen dass `index.html` entsteht.
  8. Upload von `SSG_gh_docs_bot-x86_64.AppImage`, `plugins.tar.gz`, `SHA256SUMS` via `actions/upload-artifact@v4`.
- **Job `publish`** (`needs: build`, `if: github.event_name == 'release'`, `permissions: { contents: write }`):
  - Lädt das Artifact via `actions/download-artifact@v4` und führt `gh release upload "${GITHUB_REF_NAME}" SSG_gh_docs_bot-x86_64.AppImage plugins.tar.gz SHA256SUMS --clobber` (mit `GH_TOKEN: ${{ github.token }}` und `TAG_NAME: ${{ github.event.release.tag_name }}`) aus.

### `create_appimage.sh`

- Shebang `#!/usr/bin/env bash`, `set -euo pipefail`.
- Unterstützt `SKIP_BUILD=1` (wenn `build/` bereits existiert, z. B. im CI nach `ctest`), sonst baut es `build/` wie bisher (mit `nproc`, Fallback auf `sysctl -n hw.ncpu`).
- Kopiert alle Shared Libraries (`libzip.so*`, `libpugixml.so*`, `libmd4c*.so*`) per `cp -a` in `$APP_DIR/usr/lib/` und übergibt sie an `linuxdeploy` (`--library`).
- Lädt `linuxdeploy-x86_64.AppImage` in `$BUILD_DIR/tools/` (nicht ins Repo-Root); `linuxdeploy-plugin-qt` wird entfernt.
- Ruft `APPIMAGE_EXTRACT_AND_RUN=1 ARCH=x86_64 "$LINUXDEPLOY" ... --output appimage` auf.
- Erzeugt `plugins.tar.gz` via `tar -czf plugins.tar.gz -C "$BUILD_DIR" plugins` (entpackt zu `./plugins/plugin_*.so`).

### `action.yml`

- Neues optionales Input `version` (`required: false`, `default: ""`).
- Alle Inputs und `github.action_ref` werden in `env:` an `bash` übergeben (keine direkte Shell-Interpolation `${{ ... }}` im `run:`-Block).
- Strikte Validierung: `^latest$|^v[0-9]+\.[0-9]+\.[0-9]+([+-][0-9A-Za-z.-]+)?$`.
- Download mit `curl -fsSL`; `SHA256SUMS` wird optional geladen und bei Vorhandensein mit `sha256sum -c SHA256SUMS` verifiziert.

## Schnittstellen

- `action.yml`: neues optionales Input `version` (abwärtskompatibel).
- `create_appimage.sh`: optionale Umgebungsvariable `SKIP_BUILD=1`.
- Release-Assets: `SSG_gh_docs_bot-x86_64.AppImage`, `plugins.tar.gz`, `SHA256SUMS`.

## Datenmodell

Keine Änderungen.

## Umsetzung der Akzeptanzkriterien

| AC | Umsetzung | Test |
|---|---|---|
| AC-1 | `.github/workflows/release-appimage.yml`: `ubuntu-24.04`, Trigger, getrennte Jobs mit Least-Privilege-Permissions, Artifact-Upload. | `test_workflow_triggers_and_permissions` |
| AC-2 | `.github/workflows/release-appimage.yml`: `publish`-Job mit `gh release upload ... --clobber` nur bei `release`. | `test_workflow_publish_job` |
| AC-3 | `.github/workflows/release-appimage.yml`: `ctest`, `unittest`, Smoke-Test mit `--appimage-extract` vor Upload. | `test_workflow_runs_tests_and_smoke` |
| AC-4 | `create_appimage.sh`: `bash -n`, `APPIMAGE_EXTRACT_AND_RUN=1`, `ARCH=x86_64`, kein Qt-Plugin, `libmd4c-html`, `plugins.tar.gz`, `tools/`-Pfad. | `test_create_appimage_script` |
| AC-5 | `action.yml`: kein `v2.1.0`, `version`-Input, `env:`-Übergabe, Allowlist, 3-Stufen-Auflösung, `SHA256SUMS`; ADR 0001 vorhanden. | `test_action_yml_version_resolution_and_adr` |

## Sicherheit

- Least Privilege in CI (`build`: `contents: read`; `publish`: `contents: write` nur bei `release`).
- Keine Shell-Interpolation von `${{ inputs.* }}` oder `${{ github.event.* }}` in `run:`-Blöcken.
- Strikte Version-Allowlist in `action.yml` verhindert Pfad-Traversal (`../`).
- `SHA256SUMS`-Prüfung schützt vor manipulierten oder abgebrochenen Downloads.

## Offene Punkte

- ADR 0001 steht auf `status: proposed` und muss durch den Menschen auf `accepted` gesetzt werden.
- Der erste echte Linux-`x86_64`-Build erfolgt nach dem Push über `workflow_dispatch` (oder das nächste Release).
