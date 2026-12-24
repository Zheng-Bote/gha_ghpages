<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [feature: cmake-4-compat
status: archived
archive-after:
release: 2.2.2](#feature-cmake-4-compat%0Astatus-archived%0Aarchive-after%0Arelease-222)
- [Plan — CMake 4.x: FetchContent-Abhängigkeiten aktualisieren und fest pinnen (`cmake-4-compat`)](#plan--cmake-4x-fetchcontent-abh%C3%A4ngigkeiten-aktualisieren-und-fest-pinnen-cmake-4-compat)
  - [Tasks](#tasks)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: cmake-4-compat
status: archived
archive-after:
release: 2.2.2
---

# Plan — CMake 4.x: FetchContent-Abhängigkeiten aktualisieren und fest pinnen (`cmake-4-compat`)

Reihenfolge der Umsetzung auf Branch `feature/cmake-4-compat` (Issue #4). Jede Task nennt das Akzeptanzkriterium, auf das sie einzahlt.

## Tasks

- [x] AC-1 Statische Testdatei `tests/test_cmake_deps.py` (stdlib `unittest`, SPDX-MIT-Header) mit Referenzen auf `cmake-4-compat AC-1` bis `AC-5` anlegen und vorab rot ausführen.
- [x] AC-1 `CMakeLists.txt`: `inifile-cpp` auf Commit-SHA `7e49789411beba98ca2c98940c40f7ca7e4b23b5` und `libzip` auf `v0.3.16+miniz.3.1.2` pinnen; `md4c` auf `release-0.5.3` und `pugixml` auf `v1.16` anheben.
- [x] AC-2 `CMakeLists.txt`: `nlohmann_json` auf `v3.12.0` anheben, ungenutzten `miniz`-`FetchContent`-Block entfernen, kein `CMAKE_POLICY_VERSION_MINIMUM` setzen.
- [x] AC-3 Abhängigkeits- und Lizenz-Matrix in `docs/design/cmake-4-compat.md` gegen `CMakeLists.txt` abgleichen.
- [x] AC-4 CMake-Configure und Build in `$TMPDIR` mit CMake 4.x ausführen und prüfen.
- [x] AC-5 `python3 -m unittest discover -s tests`, `sdd lint` und `sdd gate pre-merge` ausführen.
