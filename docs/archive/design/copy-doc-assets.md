<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.2](#release-222)
- [Tech Spec — Core: Statische Medien/Bilder aus docs/ mitkopieren (`copy-doc-assets`)](#tech-spec--core-statische-medienbilder-aus-docs-mitkopieren-copy-doc-assets)
  - [Architektur](#architektur)
  - [Schnittstellen](#schnittstellen)
  - [Datenmodell](#datenmodell)
  - [Umsetzung der Akzeptanzkriterien](#umsetzung-der-akzeptanzkriterien)
  - [Sicherheit](#sicherheit)
  - [Offene Punkte](#offene-punkte)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: copy-doc-assets
status: archived
archive-after:
touches:
  - include/core/doc_assets.hpp
  - src/core/site_builder.cpp
  - CMakeLists.txt
  - tests/**
release: 2.2.2
---

# Tech Spec — Core: Statische Medien/Bilder aus docs/ mitkopieren (`copy-doc-assets`)

Setzt das PRD `docs/prd/copy-doc-assets.md` um. Die Verfassung hat Vorrang; diese Tech Spec darf sie präzisieren, nie lockern.

## Architektur

Die Kopierlogik wird als eigenständige, abhängigkeitsfreie C++23-Header-Utility in `include/core/doc_assets.hpp` (`namespace ssg::core`) gekapselt — analog zu `include/plugins/css_minifier.hpp`. Dadurch lässt sie sich ohne Plugin-Loader (`.so`) plattformunabhängig per CTest testen.

`SiteBuilder` (`src/core/site_builder.cpp`) bindet den Header an zwei Stellen ein:

1. `SiteBuilder::scan_directory()` prüft nach dem rekursiven Aufruf für jedes Unterverzeichnis, ob `!sub.files.empty() || !sub.subdirs.empty()` gilt, bevor es in `node.subdirs` aufgenommen wird.
2. `SiteBuilder::build()` ruft nach `process_node(root_node)` und vor `plugin_manager.dispatch(... on_post_build ...)` `copy_doc_assets(site_ctx.source_root, site_ctx.output_root)` auf.

Da `copy_doc_assets()` komplett unabhängig von `DirNode` arbeitet, gelangen kopierte Medien nie in `DirNode::files` und damit weder in die Sidebar-Navigation noch in `search.json` oder `sitemap.xml`.

## Schnittstellen

Header `include/core/doc_assets.hpp` (`namespace ssg::core`):

- `inline bool is_doc_asset_extension(std::string_view ext)` — vergleicht `ext` ASCII-case-insensitiv gegen die feste Allowlist `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.avif`, `.svg`, `.ico`, `.pdf`.
- `inline std::size_t copy_doc_assets(const std::filesystem::path& source_root, const std::filesystem::path& output_root)` — durchläuft `source_root` mit `std::filesystem::recursive_directory_iterator(..., directory_options::none, ec)`, kopiert alle erlaubten regulären Dateien mit unverändertem relativem Pfad nach `output_root` (`copy_options::overwrite_existing`) und gibt die Anzahl kopierter Dateien zurück.

## Datenmodell

Keine Änderungen an `DirNode`, `SiteContext`, Konfigurationsdateien oder externen Formaten.

## Umsetzung der Akzeptanzkriterien

| AC | Umsetzung | Test |
|---|---|---|
| AC-1 | `is_doc_asset_extension()` + `copy_doc_assets()` in `include/core/doc_assets.hpp` | `TEST(CopyDocAssets, CopiesAllowedExtensionsAndOverwrites)` |
| AC-2 | Feste Allowlist in `is_doc_asset_extension()` | `TEST(CopyDocAssets, SkipsDisallowedExtensions)` |
| AC-3 | Filter für `.*`, `assets`, verschachteltes `output_root` und `symlink_status()` + `disable_recursion_pending()` in `copy_doc_assets()` | `TEST(CopyDocAssets, SkipsHiddenAssetsOutputAndSymlinks)` |
| AC-4 | Trennung von `DirNode::files` und Leere-Ordner-Prüfung in `SiteBuilder::scan_directory()` | `TEST(CopyDocAssets, SiteBuilderExcludesEmptyDirsFromNav)` |
| AC-5 | Aufruf `copy_doc_assets(site_ctx.source_root, site_ctx.output_root)` vor `on_post_build` in `SiteBuilder::build()` + CTest-Target in `CMakeLists.txt` | `TEST(CopyDocAssets, SiteBuilderCallsCopyBeforePostBuild)` + CMake/CTest/SDD-Gate |

## Sicherheit

- **Deny-by-default:** Nur explizit erlaubte Dateiendungen der Allowlist werden kopiert; Skripte, Quelldateien und Backup-Dateien werden ignoriert.
- **Symlink-Schutz:** `directory_options::none` verhindert das automatische Betreten von Verzeichnis-Symlinks; zusätzlich prüft `std::filesystem::symlink_status()` jeden Eintrag explizit und überspringt Symlinks sowie Nicht-reguläre Dateien.
- **Path-Traversal-Schutz:** `source_root` und `output_root` werden über `weakly_canonical()` aufgelöst; Zielpfade werden per pfadkomponentenweisem Präfix-Vergleich (`path_has_prefix`) gegen `output_root` geprüft (kein anfälliger String-Präfix-Vergleich).
- **Selbstkopie-/Rekursionsschutz:** Ist `source_root == output_root`, wird sofort `0` zurückgegeben. Liegt `output_root` innerhalb von `source_root`, wird die Rekursion für `output_root` deaktiviert.
- **Fehlerbehandlung:** Nicht-werfende `std::error_code`-Overloads verhindern unkontrollierte Abbrüche bei einzelnen unlesbaren Einträgen.

## Offene Punkte

- Keine.
