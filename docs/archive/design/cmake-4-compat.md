<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.2](#release-222)
- [Tech Spec — CMake 4.x: FetchContent-Abhängigkeiten aktualisieren und fest pinnen (`cmake-4-compat`)](#tech-spec--cmake-4x-fetchcontent-abh%C3%A4ngigkeiten-aktualisieren-und-fest-pinnen-cmake-4-compat)
  - [Architektur](#architektur)
  - [Schnittstellen](#schnittstellen)
  - [Datenmodell](#datenmodell)
  - [Abhängigkeits-Matrix (Lizenz & CMake-Kompatibilität)](#abh%C3%A4ngigkeits-matrix-lizenz--cmake-kompatibilit%C3%A4t)
  - [Umsetzung der Akzeptanzkriterien](#umsetzung-der-akzeptanzkriterien)
  - [Sicherheit](#sicherheit)
  - [Offene Punkte](#offene-punkte)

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

# Tech Spec — CMake 4.x: FetchContent-Abhängigkeiten aktualisieren und fest pinnen (`cmake-4-compat`)

Setzt das PRD `docs/prd/cmake-4-compat.md` um. Die Verfassung (`constitution.md`) hat Vorrang; diese Tech Spec darf sie präzisieren, nie lockern.

## Architektur

Betroffen ist ausschließlich die Schicht **Build-Konfiguration** (`CMakeLists.txt`) sowie eine neue statische Testdatei `tests/test_cmake_deps.py`.

`CMakeLists.txt` deklariert weiterhin `FetchContent`-Abhängigkeiten, jedoch ausschließlich auf unveränderlichen Release-Tags oder Commit-SHAs, die alle `cmake_minimum_required >= 3.5` erfüllen.

Zusätzlich erhalten die übrigen 12 Plugin-Targets `target_link_libraries(... PRIVATE nlohmann_json::nlohmann_json)` (header-only `INTERFACE`-Target), da `include/core/interfaces.hpp` über `include/model/context.hpp` `<nlohmann/json.hpp>` einbindet; zuvor fehlte dieser Include-Pfad bei diesen Targets und fiel unter Ubuntu-CI nur wegen des systemweit installierten `nlohmann-json3-dev` nicht auf.

## Schnittstellen

Keine Änderungen an `include/core/interfaces.hpp`, CLI-Parametern, `action.yml`-Inputs oder Plugin-Dateinamen.

## Datenmodell

Keine Änderungen.

## Abhängigkeits-Matrix (Lizenz & CMake-Kompatibilität)

| Abhängigkeit | Repository | Alt | Neu | `cmake_minimum_required` (Upstream) | Lizenz (SPDX) |
|---|---|---|---|---|---|
| `nlohmann_json` | `nlohmann/json` | `v3.11.2` | `v3.12.0` | `3.5...4.0` | MIT |
| `md4c` | `mity/md4c` | `release-0.5.2` | `release-0.5.3` | `3.12` | MIT |
| `inifile-cpp` | `Rookfighter/inifile-cpp` | `master` | `7e49789411beba98ca2c98940c40f7ca7e4b23b5` | `3.15` | MIT |
| `pugixml` | `zeux/pugixml` | `v1.14` | `v1.16` | `3.5...3.30` | MIT |
| `miniz` | `richgel999/miniz` | `master` | *entfernt (ungenutzt; gebündelt in `kuba--/zip`)* | — | — |
| `libzip` | `kuba--/zip` | `master` | `v0.3.16+miniz.3.1.2` | `3.15` | MIT |

*(Hinweis: `Rookfighter/inifile-cpp` pflegt keine Git-Tags oder GitHub-Releases; daher wird der aktuelle `HEAD`-Commit-SHA gepinnt.)*

## Umsetzung der Akzeptanzkriterien

| AC | Umsetzung | Test |
|---|---|---|
| AC-1 | `CMakeLists.txt`: alle `GIT_TAG`-Werte auf feste Tags oder 40-stellige Commit-SHAs setzen; keine `master`/`main`-Branches. | `test_fetchcontent_tags_pinned` |
| AC-2 | `CMakeLists.txt`: `nlohmann_json` auf `v3.12.0`, `miniz`-Block entfernen, kein `CMAKE_POLICY_VERSION_MINIMUM`. | `test_nlohmann_updated_miniz_removed_no_policy_hack` |
| AC-3 | `docs/design/cmake-4-compat.md`: Matrix mit allen 5 Abhängigkeiten, Versionen, `cmake_minimum_required` und SPDX-Lizenz `MIT`. | `test_dependency_licenses_documented` |
| AC-4 | Lokaler `cmake -S . -B "$TMPDIR/gha-ghpages-build"` + `cmake --build` unter CMake 4.x / C++23 sowie CI-Lauf von `quality_security.yml` im PR. | `test_cmake_cxx23_and_min_version` |
| AC-5 | `python3 -m unittest discover -s tests`, `sdd lint`, `sdd gate pre-merge`. | `test_cmake_deps_suite_registered` |

## Sicherheit

- Durch das Ersetzen der `master`-Branches (`inifile-cpp`, `libzip`) durch feste Tags/Commit-SHAs wird die Lieferketten-Integrität gemäß `constitution.md` (Security #4) gestärkt.
- Das Entfernen des ungenutzten `miniz` reduziert die Angriffsfläche und Build-Zeit.
- Alle 5 verbliebenen Abhängigkeiten stehen unter der MIT-Lizenz (kompatibel zur Projektlizenz).

## Offene Punkte

- Keine Blocker. Optional kann `kuba--/zip` / `inifile-cpp` bei künftigen Security-Updates weiterhin über feste Tags/SHAs nachgezogen werden.
