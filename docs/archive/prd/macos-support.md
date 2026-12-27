<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.3.0](#release-230)
- [PRD — macOS-Unterstützung für den lokalen Build (`macos-support`)](#prd--macos-unterst%C3%BCtzung-f%C3%BCr-den-lokalen-build-macos-support)
  - [Problem](#problem)
  - [Ziel](#ziel)
  - [Nutzer](#nutzer)
  - [Umfang](#umfang)
  - [Nicht-Ziele](#nicht-ziele)
  - [Akzeptanzkriterien](#akzeptanzkriterien)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: macos-support
status: archived
archive-after:
touches:
  - CMakeLists.txt
  - src/core/**
  - theme/fluid/fluid.cfg
  - .github/workflows/macos-build.yml
  - tests/**
  - README.md
  - CHANGELOG.md
  - docs/architecture/**
  - docs/development/**
  - docs/howtos/**
  - .sdd/adr-lock.json
release: 2.3.0
---

# PRD — macOS-Unterstützung für den lokalen Build (`macos-support`)

## Problem

`gh_docs_bot` baut unter macOS fehlerfrei, lädt dort aber kein einziges Plugin und erzeugt deshalb keine Seiten:

- `SiteBuilder::register_plugins()` sucht fest nach `plugin_<name>.so`, CMake erzeugt unter macOS aber `plugin_<name>.dylib`.
- Nach `cmake --install` fehlt den Plugins unter macOS der RPATH. `markdown` und `office` finden `libmd4c-html`, `libmd4c`, `libzip` und `libpugixml` nicht (`no LC_RPATH's found`).
- `theme/fluid/fluid.cfg` enthält absolute Pfade eines einzelnen Linux-Rechners.
- Kein CI-Lauf prüft macOS.

## Ziel

`gh_docs_bot` lässt sich unter macOS bauen, installieren und lokal nutzen, mit allen 14 Plugins. Unter Linux ändert sich nichts.

## Nutzer

- Maintainer sowie Entwicklerinnen und Entwickler, die auf einem Mac arbeiten.
- Autorinnen und Autoren, die ihre Seiten vor dem Push lokal auf einem Mac erzeugen.

## Umfang

- Plugin-Endung aus CMake statt fest im Code
- RPATH für installierte Plugins unter macOS
- Relative Pfade in `theme/fluid/fluid.cfg`
- Smoke-Test, der alle Plugins lädt und eine Seite erzeugt
- CI-Workflow auf einem macOS-Runner
- README, Build-Anleitung, arc42, Changelog

## Nicht-Ziele

- macOS-Artefakte in GitHub Releases, Signierung und Notarisierung
- macOS-Runner als Ziel von `action.yml`
- Windows
- Erzeugen von `include/rz_config.hpp` im Build-Ordner (eigenes Issue)
- Shell-freier Aufruf von `asciidoctor` (eigenes Issue)
- Die Konfigurationen `blue`, `tron` und `matrix`; sie gehören zum alten Projektstand ohne `[plugins]`

## Akzeptanzkriterien

- **AC-1** Der Kern bildet den Plugin-Dateinamen mit der Endung, die CMake für Shared Libraries der Plattform liefert (`CMAKE_SHARED_LIBRARY_SUFFIX`): `.dylib` unter macOS, `.so` unter Linux. In `src/core/` steht keine feste Endung `.so`.
- **AC-2** Unter macOS lädt `gh_docs_bot` direkt aus dem Build-Ordner alle 14 Plugins und erzeugt aus einer Markdown-Datei eine HTML-Seite. Ein CTest prüft das auf jeder Plattform.
- **AC-3** Nach `cmake --install` laden unter macOS ebenfalls alle 14 Plugins, ohne `DYLD_LIBRARY_PATH` und ohne Zugriff auf den Build-Ordner.
- **AC-4** `theme/fluid/fluid.cfg` enthält nur Pfade relativ zum Repository-Root; der Aufruf aus der README funktioniert auf Linux und macOS ohne Anpassung.
- **AC-5** Ein GitHub-Actions-Workflow baut und testet bei jedem Pull Request auf einem macOS-Runner, einschließlich des Laufs aus der Installation, mit `contents: read` als einziger Berechtigung.
- **AC-6** Die Linux-Wege bleiben gleich: `action.yml`, `create_appimage.sh` und `release-appimage.yml` sind unverändert; der RPATH wird nur unter macOS gesetzt.
- **AC-7** README, Build-Anleitung und arc42 (DE und EN) beschreiben den macOS-Build; der Hinweis auf die feste Endung `.so` ist entfernt.
