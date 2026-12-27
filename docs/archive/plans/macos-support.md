<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [feature: macos-support
status: archived
archive-after:
release: 2.3.0](#feature-macos-support%0Astatus-archived%0Aarchive-after%0Arelease-230)
- [Plan — macOS-Unterstützung für den lokalen Build (`macos-support`)](#plan--macos-unterst%C3%BCtzung-f%C3%BCr-den-lokalen-build-macos-support)
  - [Tasks](#tasks)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: macos-support
status: archived
archive-after:
release: 2.3.0
---

# Plan — macOS-Unterstützung für den lokalen Build (`macos-support`)

Reihenfolge der Umsetzung auf Branch `feature/macos-support`. Jede Task nennt das Akzeptanzkriterium, auf das sie einzahlt.

## Tasks

- [x] AC-1 Tests `tests/test_macos_support.py` und `tests/smoke_plugins.py` anlegen und vorab rot ausführen.
- [x] AC-1 `CMakeLists.txt`: `GHA_PLUGIN_SUFFIX` aus `CMAKE_SHARED_LIBRARY_SUFFIX` definieren, `dl` durch `CMAKE_DL_LIBS` ersetzen; `site_builder.cpp` nutzt die Definition.
- [x] AC-2 `CMakeLists.txt`: CTest `smoke_plugins` registrieren.
- [x] AC-3 `CMakeLists.txt`: `CMAKE_INSTALL_RPATH` für macOS setzen; Smoke-Test gegen die Installation ausführen.
- [x] AC-4 `theme/fluid/fluid.cfg` auf relative Pfade umstellen.
- [x] AC-5 Workflow `.github/workflows/macos-build.yml` anlegen.
- [x] AC-6 Prüfen, dass `action.yml`, `create_appimage.sh` und `release-appimage.yml` unverändert sind.
- [x] AC-7 README, `docs/development/build.md`, `docs/howtos/User_Guide_v2.md`, `docs/development/Plugin_dev_guide.md`, arc42 (DE und EN) und `CHANGELOG.md` anpassen.
- [x] AC-1 bis AC-7 `ctest`, `python3 -m unittest discover -s tests`, `sdd lint` und `sdd gate pre-merge` ausführen.
