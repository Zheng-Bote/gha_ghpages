<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.2](#release-222)
- [PRD — Core: Statische Medien/Bilder aus docs/ mitkopieren (`copy-doc-assets`)](#prd--core-statische-medienbilder-aus-docs-mitkopieren-copy-doc-assets)
  - [Problem](#problem)
  - [Ziel](#ziel)
  - [Nutzer](#nutzer)
  - [Umfang](#umfang)
  - [Nicht-Ziele](#nicht-ziele)
  - [Akzeptanzkriterien](#akzeptanzkriterien)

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

# PRD — Core: Statische Medien/Bilder aus docs/ mitkopieren (`copy-doc-assets`)

Referenz: GitHub-Issue #14.

## Problem

`SiteBuilder::scan_directory()` (`src/core/site_builder.cpp`) berücksichtigt ausschließlich Dateien, für die ein Renderer-Plugin registriert ist (`.md`, `.htm`, `.html`, `.adoc`, `.odt`, `.docx`). Statische Medien und Bilder, die direkt neben den Dokumenten innerhalb von `source_root` (`docs`) liegen (z. B. `docs/architecture/*.svg`, `docs/architecture/structurizr/*.svg`, `docs/diagrams/architecture.svg`), werden beim Build ignoriert und liefern auf GitHub Pages `404`-Fehler.

## Ziel

Co-lokalisierte statische Medien und Bilder innerhalb von `source_root` werden beim Build automatisch mit unverändertem relativem Pfad nach `output_root` kopiert, ohne in der Sidebar-Navigation, im Suchindex (`search.json`) oder in `sitemap.xml` aufzutauchen. Reine Medien-/Diagramm-Unterordner ohne renderbare Dateien erscheinen nicht mehr als leere Einträge in der Sidebar-Navigation.

## Nutzer

- Dokumentations-Autorinnen und -Autoren, die Bilder und Diagramme direkt neben Markdown-/HTML-Dateien ablegen.
- Nutzerinnen und Nutzer der GitHub Action (`action.yml`) und des `gh_docs_bot`-CLI.

## Umfang

- Neue Header-only-Utility `include/core/doc_assets.hpp` im Namespace `ssg::core` (`is_doc_asset_extension`, `copy_doc_assets`) ohne externe Abhängigkeiten.
- Aufruf von `copy_doc_assets(site_ctx.source_root, site_ctx.output_root)` in `SiteBuilder::build()` vor `on_post_build`.
- Filterung leerer `DirNode::subdirs` in `SiteBuilder::scan_directory()`, sodass Ordner ohne renderbare Dateien und ohne nicht-leere Unterordner ausgelassen werden.
- CTest-Unit-Test `tests/test_copy_doc_assets.cpp` und Registrierung in `CMakeLists.txt`.

## Nicht-Ziele

- Kopieren von Diagramm-Quellen, Skripten oder Sicherungsdateien (`.d2`, `.dsl`, `.sh`, `.md_`, `.htm_`).
- Aufnahme kopierter Medien in `DirNode::files`, Sidebar-Navigation, `search.json` oder `sitemap.xml`.
- Verfolgen oder Kopieren von Symlinks.
- Automatisches Umschreiben relativer Bild- oder Dokumentpfade in Markdown/HTML.

## Akzeptanzkriterien

- **AC-1** Reguläre Dateien in `source_root` mit erlaubter Medien-Endung (case-insensitiv: `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.avif`, `.svg`, `.ico`, `.pdf`) werden mit unverändertem relativem Pfad nach `output_root` kopiert (inkl. Erzeugen fehlender Ziel-Unterverzeichnisse und Überschreiben vorhandener Dateien).
- **AC-2** Nicht erlaubte Dateien (z. B. `.d2`, `.dsl`, `.sh`, `.md_`, `.htm_`, `.md`, `.htm`) werden von `copy_doc_assets` nicht kopiert.
- **AC-3** Versteckte Dateien/Verzeichnisse (`.*`), Verzeichnisse namens `assets` sowie `output_root` (falls innerhalb von `source_root` verschachtelt) werden übersprungen; Symlinks werden nicht kopiert oder verfolgt.
- **AC-4** Kopierte Medien landen nicht in `DirNode::files` (nicht in Sidebar-Navigation, `search.json` oder `sitemap.xml`); leere Verzeichnisse ohne renderbare Dateien (z. B. `docs/diagrams/`, `docs/architecture/structurizr/`) werden von `SiteBuilder::scan_directory()` nicht als leere Unterordner in `DirNode::subdirs` aufgenommen.
- **AC-5** `SiteBuilder::build()` ruft `copy_doc_assets(site_ctx.source_root, site_ctx.output_root)` vor `on_post_build` auf; `gh_docs_bot` und das neue CTest-Target `test_copy_doc_assets` kompilieren unter C++23 (`-Wall -Wextra -Wpedantic`), und `ctest`, `python3 -m unittest discover -s tests`, `sdd lint` sowie `sdd gate pre-merge` laufen ohne Fehler und Warnungen durch.
