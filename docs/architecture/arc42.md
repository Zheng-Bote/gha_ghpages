---
release: 2.3.0
---

# Architektur-Dokumentation — `gha_ghpages` (`gh_docs_bot`) (arc42)

- **Stand:** 2026-12-27 (Release `v2.3.0`, Projektversion `2.3.0` laut `CMakeLists.txt`)
- **System:** `gh_docs_bot` — C++23 Static Site Generator mit 14 dynamisch geladenen Shared-Library-Plugins, Fluid-Theme und Composite GitHub Action (`action.yml`).
- **Verfassung:** [constitution.md](../../constitution.md) · **Diagramm-Index:** [docs/architecture/README.md](README.md)

---

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

- [1. Einführung und Ziele](#1-einf%C3%BChrung-und-ziele)
  - [1.1 Aufgabenstellung](#11-aufgabenstellung)
  - [1.2 Qualitätsziele](#12-qualit%C3%A4tsziele)
  - [1.3 Stakeholder](#13-stakeholder)
- [2. Randbedingungen](#2-randbedingungen)
- [3. Kontextabgrenzung](#3-kontextabgrenzung)
  - [3.1 Fachlicher und technischer Kontext (D2)](#31-fachlicher-und-technischer-kontext-d2)
  - [3.2 C4 System Context (Structurizr)](#32-c4-system-context-structurizr)
- [4. Lösungsstrategie](#4-l%C3%B6sungsstrategie)
- [5. Bausteinsicht](#5-bausteinsicht)
  - [Verwendete Drittbibliotheken (`CMakeLists.txt` & `include/`)](#verwendete-drittbibliotheken-cmakeliststxt--include)
- [6. Laufzeitsicht](#6-laufzeitsicht)
- [7. Verteilungssicht](#7-verteilungssicht)
- [8. Querschnittliche Konzepte](#8-querschnittliche-konzepte)
- [9. Architekturentscheidungen](#9-architekturentscheidungen)
- [10. Qualitätsanforderungen](#10-qualit%C3%A4tsanforderungen)
- [11. Risiken und technische Schulden](#11-risiken-und-technische-schulden)
- [12. Glossar](#12-glossar)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## 1. Einführung und Ziele

### 1.1 Aufgabenstellung

`gh_docs_bot` konvertiert ein Verzeichnis mit Dokumentationsdateien (`.md`, `.htm`/`.html`, `.adoc`, `.odt`/`.docx`) anhand einer INI-Konfiguration (`config.cfg`) und eines Inja-HTML-Templates in eine statische Website (`public/` bzw. `dist/`) inklusive automatischer Seitennavigation, Suchindex, Sitemap, Asset-Kopie und HTML/CSS-Minifizierung. Das Repository stellt zusätzlich eine wiederverwendbare Composite GitHub Action (`action.yml`) für GitHub Pages bereit.

### 1.2 Qualitätsziele

| Priorität | Qualitätsziel | Konkrete Ausprägung / Beleg |
|---|---|---|
| 1 | **Erweiterbarkeit & Entkopplung** | Host-Binary (`gh_docs_bot`) und 14 Plugins (`plugin_*.so`, unter macOS `.dylib`) sind über `IPlugin`/`IRenderer`/`IPluginHost` getrennt und werden zur Laufzeit per `dlopen` geladen. |
| 2 | **Reproduzierbarkeit & Lieferkettensicherheit** | Alle `FetchContent`-Abhängigkeiten sind auf feste MIT-lizenzierte Tags/Commit-SHAs gepinnt (`CMakeLists.txt`); Releases liefern `SHA256SUMS` sowie CycloneDX-/SPDX-SBOMs. |
| 3 | **Barrierefreiheit & Modernes Web** | Fluid-Theme nutzt `light-dark()`, `@layer`, `:focus-visible`, `prefers-reduced-motion`, `@media (forced-colors: active)` und geprüfte WCAG-1.4.3-Kontraste (≥ 4,5:1 über alle 10 Themes in Light/Dark). |
| 4 | **Schnelle, wartbare Nutzung in CI** | `action.yml` lädt vorkompilierte Linux-`x86_64`-Artefakte statt bei jedem Lauf neu zu kompilieren; 3-Stufen-Versionsauflösung (ADR 0001). |

### 1.3 Stakeholder

- **Autor:innen / Maintainer:** pflegen Inhalte, Themes, Plugins und Releases (lokal auf Linux/macOS sowie via GitHub Actions).
- **CI-Consumer:** binden `Zheng-Bote/gha_ghpages` per `uses:` in eigene Deployment-Workflows ein.
- **Leser:innen:** konsumieren die generierte statische Dokumentationsseite im Browser (inkl. Tastatur-, Screenreader- und Mobile-Nutzung).

---

## 2. Randbedingungen

- **Technisch:** C++23 (`CMAKE_CXX_STANDARD 23`), CMake ≥ 3.23 (getestet unter CMake 4.x), POSIX `dlopen`/`dlsym` (`dlfcn.h`), Linux `x86_64` als offizielles AppImage-Ziel (`ubuntu-24.04`), `libcurl` als Systemabhängigkeit (`find_package(CURL REQUIRED)`).
- **Organisatorisch / Prozess:** Spec-Driven Development (`sdd`, Profil `standard`, Sprache `de`), geregelt in `constitution.md` und `AGENTS.md`. Änderungen erfolgen über Issue, Feature-Branch und PR; Merges, `sdd baseline` und ADR-Freigaben entscheidet der Mensch.
- **Rechtlich:** MIT-Lizenz (`LICENSE`), SPDX-Header für neue Quelldateien (REUSE-kompatibel). Hinweis zur Lizenzabweichung im externen `rz_wc-lib` (`LGPL-3.0` vs. `MIT`) siehe `docs/notes/web-components-origin.md`.

---

## 3. Kontextabgrenzung

### 3.1 Fachlicher und technischer Kontext (D2)

<img src="00-system-context.svg" alt="Systemkontext (D2)" height="800" width="auto">

- **Eingaben:** `gh_docs_bot` liest eine INI-Konfigurationsdatei (`config.cfg`), das rekursive Inhaltsverzeichnis (`docs/`) sowie ein HTML-Template und statische Assets aus `theme/`.
- **Optionale externe Abhängigkeit:** Nur wenn das `asciidoc`-Plugin aktiviert ist und `.adoc`-Dateien vorliegen, ruft `asciidoc_plugin.cpp` die externe `asciidoctor`-CLI via `popen` auf.
- **Ausgaben:** Das System schreibt eine vollständig statische Website (`public/` bzw. `dist/`) auf das lokale Dateisystem; ein eigenes Netzwerk-Deployment erfolgt nicht durch das Binary selbst.
- **CI-Integration:** In GitHub Actions lädt `action.yml` das AppImage, `plugins.tar.gz` und `SHA256SUMS` von GitHub Releases, führt `gh_docs_bot` aus und überlässt das Deployment nach GitHub Pages dem aufrufenden Workflow (z. B. `gh_docs_bot.yml`).

### 3.2 C4 System Context (Structurizr)

<img src="structurizr/SystemContext.svg" alt="C4 System Context" height="800" width="auto">

<img src="structurizr/SystemContext-key.svg" alt="C4 System Context Legende" height="100" width="auto">

*Unterschied zur D2-Ansicht:* Die C4-Ansicht gruppiert Datenspeicher nicht als eigene Knoten, sondern fokussiert auf Personen (`Autor:in`, `Leser:in`), das zu entwickelnde System und die direkt angebundenen externen Softwaresysteme samt Protokoll-/Technologie-Annotationen.

---

## 4. Lösungsstrategie

- **Modulare Plugin-Architektur:** Statt eines Monolithen orchestriert `SiteBuilder` einen `PluginManager`, der aktivierte Plugins (`plugin_<name>.so`, unter macOS `.dylib`) zur Laufzeit lädt. Jeder Dateityp (`.md`, `.htm`/`.html`, `.adoc`, `.odt`/`.docx`) wird über `IRenderer` angebunden; Querschnittsfunktionen nutzen Lifecycle- und MD4C-Event-Hooks.
- **Event-basiertes Markdown-Rendering & zustandsbasierter CSS-Minifier:** TOC- und Auto-ID-Generierung hängen direkt an MD4C-Parser-Events (kein fragiles HTML-Regex). `include/plugins/css_minifier.hpp` ersetzt Regex-Minifizierung durch einen zustandsbasierten Scanner mit balanciertem Lookahead (erhält Nachfahren-Kombinatoren vor `:`, Strings und `url(...)`).
- **Modernes, abhängigkeitsfreies Fluid-Theme:** `theme/fluid/assets/css/` nutzt Baseline-Widely-Available-Features (`light-dark()`, `@layer`, `oklch()`, `color-mix(in oklab, ...)`, `:focus-visible`, `prefers-reduced-motion`, `@media (forced-colors: active)`) ohne CSS-Build-Step.
- **Vorkompilierte Linux-`x86_64`-Releases:** `.github/workflows/release-appimage.yml` baut und testet AppImage + `plugins.tar.gz` + `SHA256SUMS` nativ auf `ubuntu-24.04` und lädt sie automatisch bei `release: [published]` hoch.

---

## 5. Bausteinsicht

<img src="01-building-blocks.svg" alt="Bausteinsicht Ebene 1" height="800" width="auto">

- **Host-Prozess (`gh_docs_bot`):** `src/main.cpp` liest die beiden CLI-Argumente (`<config_file> <input_dir>`), instanziiert `SiteBuilder` (`src/core/site_builder.cpp`) und ruft `register_plugins()` sowie `build()` auf. `PluginManager` (`include/core/plugin_manager.hpp`) implementiert `IPluginHost`, verwaltet `dlopen`/`dlclose`-Handles per RAII und verteilt Hooks an alle geladenen Plugins.
- **Schnittstellen & Datenmodell:** `include/core/interfaces.hpp` definiert `IPlugin`, `IRenderer`, `IPluginHost` sowie die C-Fabriktypen `create_plugin`/`destroy_plugin`. `include/model/context.hpp` stellt `SiteContext`, `PageContext` und `Header` als reine Kontextstrukturen bereit (`nlohmann::json` für Konfiguration und Seiten-Metadaten).
- **14 Shared-Library-Plugins (`src/plugins/`):**
  - *Renderer (4):* `markdown` (`md4c` + `md4c-html`), `html`, `asciidoc` (`asciidoctor` CLI), `office` (`pugixml` + `zip`/bundled `miniz` für ODT/DOCX).
  - *Content-Hooks (7):* `toc`, `breadcrumb`, `emoji`, `info`, `mermaid`, `reading_time`, `shortcode`.
  - *Post-Build (3):* `search` (`search.json`), `sitemap` (`sitemap.xml` + Ordner-`index.html`), `minify` (delegiert CSS an `include/plugins/css_minifier.hpp`).
- **Themes & Frontend (`theme/`):** Inja-Templates (`theme/desktop/fluid_template.html` als Default), Themes (`fluid`, `blue`, `matrix`, `tron`), Fluid-CSS (`tokens.css`, `layouts.css`, `fluid.css`), Theme-JS (`fluid_theme.js`, `fluid_core.js`, `fluid_gallery.js`, `fluid_share.js`, `search.js`) und Web-Components (`rz-*.js`, siehe `docs/notes/web-components-origin.md`).
- **Build & Packaging:** `CMakeLists.txt` + `configure/` (generiert `include/rz_config.hpp`, verwaltet `FetchContent` und CTest), `create_appimage.sh`, `action.yml` und `.github/workflows/`.

### Verwendete Drittbibliotheken (`CMakeLists.txt` & `include/`)

| Bibliothek | Einbindung / Version | Zweck | Lizenz |
|---|---|---|---|
| `nlohmann/json` | `FetchContent` `v3.12.0` | JSON-Kontext & `search.json` | MIT |
| `mity/md4c` | `FetchContent` `release-0.5.3` | Markdown-Parser (`md4c`, `md4c-html`) | MIT |
| `Rookfighter/inifile-cpp` | `FetchContent` `7e49789411beba98ca2c98940c40f7ca7e4b23b5` | Parsing von `config.cfg` | MIT |
| `zeux/pugixml` | `FetchContent` `v1.16` | XML-Parsing im `office`-Plugin | MIT |
| `kuba--/zip` | `FetchContent` `v0.3.16+miniz.3.1.2` | ZIP-Entpacken (ODT/DOCX, inkl. `miniz`) | MIT |
| `pantor/inja` | Vendored `include/inja.hpp` | HTML-Templating | MIT |
| `libcurl` | Systempaket (`find_package(CURL)`) | Build-Abhängigkeit | curl |

---

## 6. Laufzeitsicht

<img src="02-build-pipeline.svg" alt="Build-Pipeline" height="800" width="auto">

- **1. Initialisierung:** `SiteBuilder::load_config()` parst `config.cfg` (`template`, `output`, `assets`, `base_path`, `[plugins]` `path`/`enabled`). `register_plugins()` lädt jedes aktivierte Plugin als `plugin_<name>.so` (unter macOS `.dylib`) via `dlopen(..., RTLD_NOW)` und ruft `create_plugin(this)` auf. Anschließend wird `on_init(site_ctx)` verteilt, das Ausgabeverzeichnis neu angelegt und `assets/` rekursiv kopiert.
- **2. Scan:** `scan_directory()` traversiert `source_root` rekursiv, ignoriert versteckte Einträge (`.*`) sowie Verzeichnisse namens `assets`, prüft unterstützte Endungen über `plugin_manager.get_renderer(ext)` und sortiert Ordner und Dateien alphabetisch in `DirNode`.
- **3. Pro Datei:** `process_node()` / `process_file()` ruft `on_before_render(page_ctx)`, rendert den Inhalt über `IRenderer::render(page_ctx)` (bei Markdown inkl. `dispatch_md_enter`/`dispatch_md_leave`/`dispatch_md_text` für z. B. `toc`), führt `on_after_render(page_ctx)` aus, baut die Seitennavigation (`generate_nav_html()`), rendert das Inja-Template und schreibt die `.html`-Datei.
- **4. Post-Build:** Nach der letzten Datei läuft `dispatch(on_post_build)` für dateiübergreifende Aufgaben (`search`, `sitemap`, `minify`).

---

## 7. Verteilungssicht

<img src="03-deployment.svg" alt="Verteilungssicht" height="800" width="auto">

- **Release-Build (`.github/workflows/release-appimage.yml`):** Läuft nativ auf `ubuntu-24.04` (`x86_64`) bei `release: [published]` und `workflow_dispatch`. Der `build`-Job (`contents: read`) kompiliert mit `gcc-14`/`g++-14`, führt `ctest` und `python3 -m unittest discover -s tests` aus, erzeugt via `SKIP_BUILD=1 ./create_appimage.sh` (mit `APPIMAGE_EXTRACT_AND_RUN=1`, ohne FUSE) `SSG_gh_docs_bot-x86_64.AppImage` und `plugins.tar.gz`, erstellt `SHA256SUMS` und führt einen Smoke-Test (`--appimage-extract` + `AppRun`) durch.
- **Publish & SBOM:** Bei `release: [published]` lädt der `publish`-Job (`contents: write`) die drei Dateien per `gh release upload ... --clobber` hoch. Parallel erzeugt `.github/workflows/sbom.yml` CycloneDX- und SPDX-SBOMs und hängt sie an dasselbe Release an.
- **macOS-Build (`.github/workflows/macos-build.yml`):** Baut und testet bei Pull Requests auf einem macOS-Runner, auch aus der Installation. macOS-Artefakte werden nicht veröffentlicht.
- **Consumer-Ausführung (`action.yml`):** Lädt die passende Release-Version nach ADR 0001 (`inputs.version` → `github.action_ref` bei `v*`-Tag → `releases/latest/download` bei `@main`/`./`), prüft `SHA256SUMS` (sofern vorhanden), extrahiert das AppImage und startet `AppRun` mit `LD_LIBRARY_PATH="$PWD/squashfs-root/usr/lib"`.

---

## 8. Querschnittliche Konzepte

- **Sicherheit:**
  - `constitution.md` verbietet Secrets im Repo, fordert Least Privilege in CI-Workflows (`contents: read` im Build-Job, `contents: write` nur im Publish-Job), feste Dependency-Pins und SPDX-Header (MIT/REUSE).
  - `action.yml` übergibt alle Inputs und `github.action_ref` ausschließlich über `env:` (keine `${{ }}`-Interpolation in `run:`) und validiert `version` gegen eine strikte Allowlist (`latest` oder SemVer-Tag `vX.Y.Z...`).
  - Statische Analysen & SBOM: `.github/workflows/quality_security.yml` (CodeQL, Cppcheck, CVE/SBOM via `cdxgen`, Clang-Tidy).
  - `css_minifier.hpp` verzichtet vollständig auf `std::regex` (kein katastrophales Backtracking).
- **Theming & Barrierefreiheit (Fluid-Theme):**
  - Explizite Cascade Layers `@layer reset, tokens, base, layout, components, utilities;` über `tokens.css`, `layouts.css` und `fluid.css`.
  - Einmaliges `light-dark()`-Mapping auf `:root` (funktioniert auch ohne JS nach `prefers-color-scheme`) kombiniert mit `<meta name="color-scheme" content="light dark">` und `:root[data-mode="light"|"dark"]`.
  - Kontrast-Tokens (`--color-on-primary`, `--color-on-primary-soft`, `--color-on-primary-dark`, `--color-accent-text`) und Status-Tokens erreichen automatisch geprüft ≥ 4,5:1 (WCAG 1.4.3) in allen 10 Themes (Light & Dark).
  - `:focus-visible`, `.visually-hidden` (inkl. `.toggle-input`), `prefers-reduced-motion: no-preference`, `@media (forced-colors: active)` und `color-mix(in oklab, ...)`.
- **Tests & Qualitätssicherung:**
  - CTest (`tests/test_minify_css.cpp`): testet `ssg::plugins::minify_css` gegen Selektor-/Deklarations-Doppelpunkte, Nesting, Strings, `url(...)`, `calc(...)` und die realen `theme/fluid/assets/css/*.css`.
  - Python `unittest` (`tests/`): `test_fluid_css.py` (12 Tests), `test_fluid_css_tokens.py` (9 Tests inkl. 80 WCAG-Kontrastprüfungen), `test_cmake_deps.py` (5 Tests), `test_rz_webcomponents.py` (3 Tests inkl. `node --check`), `test_release_appimage.py` (5 Tests inkl. YAML-, `bash -n`- und Versionsauflösungs-Checks) — insgesamt 34 Python-Tests.
  - SDD-Prüfungen: `sdd lint` und `sdd gate pre-merge` (Profil `standard`).
- **Speicher- & Lebenszyklus-Management:** In `PluginManager` wird `libraries` vor `plugins` deklariert, sodass bei der Zerstörung zuerst alle Plugin-Instanzen über ihren Custom-Deleter (`destroy_plugin`) freigegeben und erst danach die Shared Libraries per `dlclose` entladen werden.

---

## 9. Architekturentscheidungen

| ADR | Titel | Status | Link |
|---|---|---|---|
| ADR 0001 | Dynamische Release-Version in `action.yml` | `accepted` (gelockt in `.sdd/adr-lock.json`) | [0001-dynamische-release-version-in-action-yml.md](../adr/0001-dynamische-release-version-in-action-yml.md) |

---

## 10. Qualitätsanforderungen

- **Funktionale Korrektheit:** Jedes aktive PRD-Kriterium (`AC-<n>`) ist durch mindestens einen Test referenziert (`SDD-022`/`SDD-025`).
- **Build-Stabilität:** Clean Configure & Build unter CMake 4.x und C++23 (`gcc-14` in CI, `AppleClang` lokal auf macOS) ohne `CMAKE_POLICY_VERSION_MINIMUM`.
- **Barrierefreiheit:** Textkontraste ≥ 4,5:1 in allen 10 Themes (Light & Dark), Tastatur-Fokus ohne `outline: none`, Respekt vor `prefers-reduced-motion` und `forced-colors`.
- **Nutzlast:** Keine ungenutzten `tokens.css`-Kopien in den 6 kompilierten Svelte-5-Bundles (Einsparung ~152,5 KB in Issue #8).

---

## 11. Risiken und technische Schulden

- **Fehlende Svelte-Quellen für 6 Fluid-Web-Components:** `Zheng-Bote/rz_wc-lib` (`v0.2.0`) enthält nur ältere Versionen ohne `rz-weather`/`rz-environment` und wurde im Commit `95de5bc` auf `LGPL-3.0` umgestellt (während `package.json` `MIT` angibt). Bis zur Rückportierung werden die 6 Bundles in `theme/fluid/assets/js/` direkt gepflegt (siehe [web-components-origin.md](../notes/web-components-origin.md)).
- **`popen()` im AsciiDoc-Plugin:** `src/plugins/asciidoc_plugin.cpp:48` ruft `asciidoctor` über `popen(cmd.c_str(), "r")` auf. Bei nicht vertrauenswürdigen Dateipfaden sollte auf eine shell-freie Prozessausführung oder striktes Escaping geprüft werden.
- **`minify_html` nutzt Regex:** Im Gegensatz zu `minify_css` arbeitet `MinifyPlugin::minify_html` weiterhin mit `std::regex` (z. B. `>\s+<`).
- **Altlasten in `src/plugins/`:** Drei unreferenzierte Dateien (`_breadcrumb_plugin copy.cpp`, `_sitemap_plugin copy.cpp`, `_shortcode_plugin.cpp_gemini`) liegen noch im Repository.
- **In-Tree-Generierung von `include/rz_config.hpp`:** `configure/CMakeLists.txt` überschreibt bei jedem `cmake`-Lauf die getrackte Datei `include/rz_config.hpp` im Quellverzeichnis (z. B. `CMAKE_CXX_COMPILER`).
- **Ungenutztes `rz-imagecard.js` & ältere Templates:** `theme/fluid/assets/js/rz-imagecard.js` sowie `theme/desktop/fluid.html` und `_fluid_template.html` sind aktuell nicht aktiv eingebunden.
- **Fehlende Webfonts im `tron`-Theme:** `tokens.css` referenziert `"Orbitron", "Inter"`, die in `fluid_template.html` nicht geladen werden (Fallback auf `sans-serif`).

---

## 12. Glossar

| Begriff | Bedeutung |
|---|---|
| **SSG** | Static Site Generator (`gh_docs_bot`). |
| **Inja** | Header-only C++-Template-Engine (`include/inja.hpp`) mit Jinja2-ähnlicher Syntax. |
| **MD4C** | In C geschriebener, event-basierter CommonMark/GFM-Parser (`md4c`, `md4c-html`). |
| **AppImage** | Portables Linux-Einzeldatei-Format (`SSG_gh_docs_bot-x86_64.AppImage`), in CI per `--appimage-extract` ohne FUSE ausgeführt. |
| **SDD** | Spec-Driven Development — Prüfwerkzeug (`sdd`) für Verfassung, ADRs, PRDs, Tech Specs, Pläne und `AC-<n>`-Rückverfolgbarkeit. |
| **SBOM** | Software Bill of Materials (hier CycloneDX und SPDX, erzeugt durch `sbom.yml`). |
