<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.2](#release-222)
- [PRD — CI: Linux x86_64 AppImage & `plugins.tar.gz` bauen + dynamische `action.yml`-Version (`release-appimage-ci`)](#prd--ci-linux-x86_64-appimage--pluginstargz-bauen--dynamische-actionyml-version-release-appimage-ci)
  - [Problem](#problem)
  - [Ziel](#ziel)
  - [Nutzer](#nutzer)
  - [Umfang](#umfang)
  - [Nicht-Ziele](#nicht-ziele)
  - [Akzeptanzkriterien](#akzeptanzkriterien)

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

# PRD — CI: Linux x86_64 AppImage & `plugins.tar.gz` bauen + dynamische `action.yml`-Version (`release-appimage-ci`)

## Problem

- Auf macOS (`arm64`) kann `SSG_gh_docs_bot-x86_64.AppImage` nicht nativ (und ohne Container-Runtime gar nicht lokal) gebaut werden.
- Ein automatisierter Build-Workflow für `SSG_gh_docs_bot-x86_64.AppImage` und `plugins.tar.gz` fehlt bisher (`v2.1.0` wurde manuell erstellt).
- `create_appimage.sh` lädt das ungenutzte `linuxdeploy-plugin-qt-x86_64.AppImage`, setzt `APPIMAGE_EXTRACT_AND_RUN=1` nicht (nötig in CI/Containern ohne FUSE), bündelt `libmd4c-html.so*` nicht und erzeugt kein `plugins.tar.gz`.
- In `action.yml` ist `v2.1.0` fest verdrahtet und muss bei jedem Release manuell angepasst werden.

## Ziel

Ein GitHub-Actions-Workflow baut `SSG_gh_docs_bot-x86_64.AppImage`, `plugins.tar.gz` und `SHA256SUMS` nativ auf `ubuntu-24.04` (`x86_64`), führt Tests sowie einen Smoke-Test aus und lädt die Artefakte bei `release: [published]` ins Release (sowie bei `workflow_dispatch` als Workflow-Artifact). `action.yml` löst die Release-Version dynamisch in drei Stufen auf, ohne gepinnte Nutzer (`@vX.Y.Z`) zu brechen.

## Nutzer

- Maintainer beim Erstellen neuer Releases (auch von macOS aus).
- Nutzerinnen und Nutzer der Composite GitHub Action `Zheng-Bote/gha_ghpages`.

## Umfang

- Neuer Workflow `.github/workflows/release-appimage.yml` (`ubuntu-24.04`, `release: [published]` + `workflow_dispatch`).
- Anpassung von `create_appimage.sh` (`APPIMAGE_EXTRACT_AND_RUN=1`, `ARCH=x86_64`, ohne Qt-Plugin, inkl. `libmd4c-html.so*`, `plugins.tar.gz`, Download von `linuxdeploy` in `$BUILD_DIR/tools/`).
- Anpassung von `action.yml` (optionales Input `version`, 3-Stufen-Auflösung via `env:` + strikte Validierung, `curl -fsSL`, `SHA256SUMS`-Prüfung).
- ADR-Entwurf `docs/adr/0001-dynamische-release-version-in-action-yml.md` (`status: proposed`).
- Statische Tests in `tests/test_release_appimage.py` (inkl. `bash -n create_appimage.sh` und YAML-/Logik-Checks).

## Nicht-Ziele

- ARM64-Linux-AppImage oder macOS-App-Bundle.
- Änderung an C++-Code, `CMakeLists.txt`, `theme/` oder `sbom.yml`.
- Automatisches Anpassen von `constitution.md` vor menschlicher Freigabe von ADR 0001.

## Akzeptanzkriterien

- **AC-1** `.github/workflows/release-appimage.yml` nutzt `ubuntu-24.04`, triggert auf `release: [published]` und `workflow_dispatch`, hat minimale Rechte (`contents: write` nur für den Release-Job, `contents: read` im Build-Job) und baut `SSG_gh_docs_bot-x86_64.AppImage`, `plugins.tar.gz` und `SHA256SUMS` (Upload als Workflow-Artifact).
- **AC-2** Bei `release: [published]` lädt der Workflow dieselben drei Dateien per `gh release upload ... --clobber` ohne Kollision mit `sbom.yml` in das veröffentlichte GitHub Release hoch.
- **AC-3** Vor dem Upload führt der Workflow `ctest --output-on-failure`, `python3 -m unittest discover -s tests` sowie einen Smoke-Test des extrahierten AppImages (`--appimage-extract` + `AppRun`) aus.
- **AC-4** `create_appimage.sh` besteht `bash -n`, nutzt `#!/usr/bin/env bash`, setzt `APPIMAGE_EXTRACT_AND_RUN=1` und `ARCH=x86_64`, lädt kein `linuxdeploy-plugin-qt` mehr, legt `linuxdeploy` unter `$BUILD_DIR/tools/` ab, bündelt alle benötigten `.so`-Bibliotheken (inkl. `libmd4c-html.so*`) und erzeugt `plugins.tar.gz` im Layout `./plugins/plugin_*.so`.
- **AC-5** `action.yml` enthält kein fest verdrahtetes `v2.1.0` mehr; es bietet das optionale Input `version`, übergibt `inputs.version` und `github.action_ref` sicher über `env:`, validiert gegen eine strikte Allowlist, löst bei `v*`-Tags auf exakt diesen Tag und bei `@main`/`./` auf `releases/latest/download` auf und prüft `SHA256SUMS` sofern vorhanden (begründet in ADR 0001).
