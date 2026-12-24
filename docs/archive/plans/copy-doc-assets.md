<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [feature: copy-doc-assets
status: archived
archive-after:
release: 2.2.2](#feature-copy-doc-assets%0Astatus-archived%0Aarchive-after%0Arelease-222)
- [Plan — Core: Statische Medien/Bilder aus docs/ mitkopieren (`copy-doc-assets`)](#plan--core-statische-medienbilder-aus-docs-mitkopieren-copy-doc-assets)
  - [Tasks](#tasks)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: copy-doc-assets
status: archived
archive-after:
release: 2.2.2
---

# Plan — Core: Statische Medien/Bilder aus docs/ mitkopieren (`copy-doc-assets`)

Reihenfolge der Umsetzung. Jede Task nennt das Akzeptanzkriterium, auf das sie einzahlt.

## Tasks

- [x] AC-1, AC-2, AC-3 Header `include/core/doc_assets.hpp` mit `is_doc_asset_extension()` und `copy_doc_assets()` (Allowlist, Pfaderhalt, `.*`/`assets`/`output_root`-Filter, Symlink- und Path-Traversal-Schutz) erstellen
- [x] AC-4, AC-5 `src/core/site_builder.cpp` anpassen: `doc_assets.hpp` einbinden, leere Unterordner in `scan_directory()` überspringen und `copy_doc_assets()` in `build()` vor `on_post_build` aufrufen
- [x] AC-1, AC-2, AC-3, AC-4, AC-5 Unit-Tests in `tests/test_copy_doc_assets.cpp` schreiben und in `CMakeLists.txt` unter `BUILD_TESTING` registrieren
- [x] AC-5 Build & `ctest` in `$TMPDIR` (inkl. Zurücksetzen von `include/rz_config.hpp`), `python3 -m unittest discover -s tests`, `sdd lint` und `sdd gate pre-merge` erfolgreich ausführen
