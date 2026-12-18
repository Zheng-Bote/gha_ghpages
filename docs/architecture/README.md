<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

- [Architektur-Diagramme — Index](#architektur-diagramme--index)
  - [Übersicht](#%C3%9Cbersicht)
  - [Quellen (Code-Belege)](#quellen-code-belege)
  - [Rendering](#rendering)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

# Architektur-Diagramme — Index

Index der codebasierten Architekturdiagramme für `gha_ghpages` (`gh_docs_bot`). Alle fachlichen Erklärungen stehen in [arc42.md](arc42.md).

- **Stand:** 2026-12-18 (`448e7a1`)
- **Hinweis:** Das kompakte Übersichts-SVG für die Root-`README.md` liegt unter [docs/diagrams/architecture.svg](../diagrams/architecture.svg).

## Übersicht

| Nr. | Diagramm | Fokus | arc42-Abschnitt | SVG |
|---|---|---|---|---|
| 00 | Systemkontext (D2) | Akteure, Dateisystem, externe Systeme (`GitHub Releases`, `asciidoctor`, `GitHub Pages`) | §3 Kontextabgrenzung | [00-system-context.svg](00-system-context.svg) |
| — | C4 System Context (Structurizr) | Zweite Darstellung von 00 mit C4-Notation & Technologien | §3 Kontextabgrenzung | [structurizr/SystemContext.svg](structurizr/SystemContext.svg) ([Legende](structurizr/SystemContext-key.svg)) |
| 01 | Bausteinsicht Ebene 1 | Host-Prozess, `IPlugin`/`IRenderer`, Datenmodell, 14 Plugins, Themes, Packaging | §5 Bausteinsicht | [01-building-blocks.svg](01-building-blocks.svg) |
| 02 | Build-Pipeline | 4-stufiger Laufzeitablauf (`load_config` → `scan` → pro Datei → `on_post_build`) | §6 Laufzeitsicht | [02-build-pipeline.svg](02-build-pipeline.svg) |
| 03 | Verteilungssicht | Release-CI (`ubuntu-24.04`), GitHub Releases, `action.yml`, GitHub Pages | §7 Verteilungssicht | [03-deployment.svg](03-deployment.svg) |

## Quellen (Code-Belege)

- `src/main.cpp` (`main`, CLI-Argumente)
- `include/core/site_builder.hpp`, `src/core/site_builder.cpp` (`SiteBuilder`, `load_config`, `register_plugins`, `scan_directory`, `build`)
- `include/core/plugin_manager.hpp` (`PluginManager`, `dlopen`/`dlsym`, `LibraryHandle`)
- `include/core/interfaces.hpp` (`IPlugin`, `IRenderer`, `IPluginHost`)
- `include/model/context.hpp` (`SiteContext`, `PageContext`, `Header`)
- `include/plugins/css_minifier.hpp`, `src/plugins/minify_plugin.cpp`, `src/plugins/asciidoc_plugin.cpp`
- `CMakeLists.txt`, `configure/CMakeLists.txt`, `create_appimage.sh`, `action.yml`
- `.github/workflows/release-appimage.yml`, `sbom.yml`, `quality_security.yml`, `gh_docs_bot.yml`
- `constitution.md`, `docs/adr/0001-dynamische-release-version-in-action-yml.md`

## Rendering

Voraussetzungen: `d2` (≥ 0.10 mit TALA-Layout) und `structurizr`.

```sh
./docs/architecture/render.sh
```
