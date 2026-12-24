<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.2](#release-222)
- [PRD — CMake 4.x: FetchContent-Abhängigkeiten aktualisieren und fest pinnen (`cmake-4-compat`)](#prd--cmake-4x-fetchcontent-abh%C3%A4ngigkeiten-aktualisieren-und-fest-pinnen-cmake-4-compat)
  - [Problem](#problem)
  - [Ziel](#ziel)
  - [Nutzer](#nutzer)
  - [Umfang](#umfang)
  - [Nicht-Ziele](#nicht-ziele)
  - [Akzeptanzkriterien](#akzeptanzkriterien)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: cmake-4-compat
status: archived
archive-after:
touches:
  - CMakeLists.txt
  - tests/**
release: 2.2.2
---

# PRD — CMake 4.x: FetchContent-Abhängigkeiten aktualisieren und fest pinnen (`cmake-4-compat`)

## Problem

In `.github/workflows/quality_security.yml` (sowie in `.github/workflows/sbom.yml` und `create_appimage.sh`) bricht `cmake -S . -B build` unter CMake 4.x (aktueller `ubuntu-latest`-Runner und aktuelle lokale Installationen) ab, weil `cmake_minimum_required(VERSION < 3.5)` entfernt wurde:

- `nlohmann_json` ist auf `v3.11.2` gepinnt und verlangt CMake < 3.5.
- `inifile-cpp`, `miniz` und `libzip` (`kuba--/zip`) zeigen auf den beweglichen Branch `master` statt auf feste Tags oder Commit-SHAs (widerspricht `constitution.md`, Security #4).
- `richgel999/miniz` wird per `FetchContent` geladen und gebaut, obwohl weder `src/` noch `include/` darauf verweisen (`kuba--/zip` bringt `miniz` bereits mit).

## Ziel

`CMakeLists.txt` konfiguriert und baut `gh_docs_bot` inkl. aller Plugins unter CMake 4.x und C++23 sauber — ohne globales `CMAKE_POLICY_VERSION_MINIMUM`-Workaround-Flag und ohne bewegliche Branch-Namen (`master`) in `FetchContent_Declare`.

## Nutzer

- Maintainer und CI-Workflows (`quality_security.yml`, `sbom.yml`, `create_appimage.sh`).
- Entwicklerinnen und Entwickler mit lokalem CMake 4.x.

## Umfang

- Aktualisieren und festes Pinnen aller genutzten `FetchContent`-Abhängigkeiten in `CMakeLists.txt` auf CMake-4-kompatible, MIT-lizenzierte Release-Tags bzw. Commit-SHAs (`nlohmann_json`, `md4c`, `inifile-cpp`, `pugixml`, `libzip`).
- Entfernen der ungenutzten `miniz`-`FetchContent`-Deklaration aus `CMakeLists.txt`.
- Statische Testdatei `tests/test_cmake_deps.py` zur Absicherung von Pinning, fehlendem `master`, fehlendem globalen `CMAKE_POLICY_VERSION_MINIMUM` und Lizenz-/Versionsdokumentation.
- Lokale Prüfung des CMake-Configure- und Build-Laufs in `$TMPDIR` mit CMake 4.x.

## Nicht-Ziele

- Umstellung von `FetchContent` auf einen anderen Paketmanager oder reine Systempakete.
- Änderungen an `action.yml`, `include/core/interfaces.hpp`, C++-Fachlogik oder `theme/`.
- Behebung eventueller separater, vorbestehender Cppcheck-/Clang-Tidy-/CodeQL-Warnungen.

## Akzeptanzkriterien

- **AC-1** `CMakeLists.txt` enthält in `FetchContent_Declare` keinen beweglichen Branch-Namen (wie `master` oder `main`); jede verbliebene Abhängigkeit ist auf einen festen Release-Tag oder einen 40-stelligen Commit-SHA gepinnt.
- **AC-2** `nlohmann_json` ist auf `v3.12.0` (oder neuer) aktualisiert; die ungenutzte `miniz`-`FetchContent`-Deklaration ist entfernt; `CMakeLists.txt` benötigt kein globales `CMAKE_POLICY_VERSION_MINIMUM`.
- **AC-3** Alle verbliebenen `FetchContent`-Abhängigkeiten (`nlohmann_json`, `md4c`, `inifile-cpp`, `pugixml`, `libzip`) sind MIT-lizenziert und in `docs/design/cmake-4-compat.md` mit Version, CMake-Mindestversion und Lizenz dokumentiert.
- **AC-4** `cmake -S . -B "$TMPDIR/..."` (Konfiguration unter CMake 4.x) und der Build von `gh_docs_bot` inkl. aller in `CMakeLists.txt` definierten Plugins laufen unter C++23 ohne Fehler durch (bzw. bei macOS-spezifischen Unterschieden dokumentiert und per CI in `quality_security.yml` geprüft).
- **AC-5** `python3 -m unittest discover -s tests`, `sdd lint` und `sdd gate pre-merge` laufen ohne neue Fehler durch.
