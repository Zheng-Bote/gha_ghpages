<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.3.0](#release-230)
- [Tech Spec — macOS-Unterstützung für den lokalen Build (`macos-support`)](#tech-spec--macos-unterst%C3%BCtzung-f%C3%BCr-den-lokalen-build-macos-support)
  - [Architektur](#architektur)
  - [Schnittstellen](#schnittstellen)
  - [Datenmodell](#datenmodell)
  - [Umsetzung der Akzeptanzkriterien](#umsetzung-der-akzeptanzkriterien)
  - [Sicherheit](#sicherheit)
  - [Offene Punkte](#offene-punkte)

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

# Tech Spec — macOS-Unterstützung für den lokalen Build (`macos-support`)

Setzt das PRD `docs/prd/macos-support.md` um. Die Verfassung (`constitution.md`) hat Vorrang.

## Architektur

- **Kern:** `SiteBuilder::register_plugins()` setzt den Dateinamen aus `plugin_<name>` und `GHA_PLUGIN_SUFFIX` zusammen. CMake definiert den Wert aus `CMAKE_SHARED_LIBRARY_SUFFIX`. So passt die gesuchte Endung immer zu den gebauten Dateien, ohne Fallunterscheidung im C++-Code.
- **Build-Konfiguration:** Unter macOS setzt `CMAKE_INSTALL_RPATH` den Pfad `@loader_path/../../<libdir>`. Er zeigt von `bin/plugins/` auf das Verzeichnis, in das `md4c`, `zip` und `pugixml` installiert werden.
- **Themes:** `fluid.cfg` nutzt Pfade relativ zum Arbeitsverzeichnis, also zum Repository-Root.
- **Automation:** Ein eigener Workflow baut und testet auf macOS. Die Linux-Workflows bleiben gleich.

## Schnittstellen

`include/core/interfaces.hpp`, CLI-Parameter und die Inputs von `action.yml` ändern sich nicht. Ein ADR ist deshalb nicht nötig.

## Datenmodell

Keine Änderungen.

## Umsetzung der Akzeptanzkriterien

| AC | Umsetzung | Test |
|---|---|---|
| AC-1 | `CMakeLists.txt`, `src/core/site_builder.cpp` | `test_plugin_suffix_from_cmake` |
| AC-2 | `tests/smoke_plugins.py` als CTest | `smoke_plugins`, `test_smoke_test_covers_all_plugins` |
| AC-3 | `CMAKE_INSTALL_RPATH` unter macOS | `test_install_rpath_only_on_macos`, Smoke-Test der Installation in `macos-build.yml` |
| AC-4 | `theme/fluid/fluid.cfg` | `test_fluid_cfg_paths_are_relative` |
| AC-5 | `.github/workflows/macos-build.yml` | `test_macos_workflow` |
| AC-6 | RPATH nur bei `APPLE`; Linux-Packaging unverändert | `test_install_rpath_only_on_macos`, `git diff --stat` |
| AC-7 | README, Build-Anleitung, arc42 | `test_docs_updated` |

## Sicherheit

Keine neuen Abhängigkeiten. Der Workflow erhält nur `contents: read`. Der RPATH ist relativ zum Plugin und enthält keine Pfade des Build-Rechners.

## Offene Punkte

- Der Linux-Build ist lokal auf dem Mac nicht prüfbar; ihn belegt die CI des Pull Requests.
