---
release: 2.2.3
---

# Architecture Documentation — `gha_ghpages` (`gh_docs_bot`) (arc42)

- **Date:** 2026-12-18 (Release `v2.2.3`, project version `2.2.3` per `CMakeLists.txt`)
- **System:** `gh_docs_bot` — C++23 Static Site Generator with 14 dynamically loaded shared-library plugins, Fluid UI theme, and composite GitHub Action (`action.yml`).
- **Constitution:** [constitution.md](../../constitution.md) · **Diagram Index:** [docs/architecture/README.md](README.md) · **German version:** [arc42.md](arc42.md)

---

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

- [1. Introduction and Goals](#1-introduction-and-goals)
  - [1.1 Requirements Overview](#11-requirements-overview)
  - [1.2 Quality Goals](#12-quality-goals)
  - [1.3 Stakeholders](#13-stakeholders)
- [2. Architecture Constraints](#2-architecture-constraints)
- [3. Context and Scope](#3-context-and-scope)
  - [3.1 Business and Technical Context (D2)](#31-business-and-technical-context-d2)
  - [3.2 C4 System Context (Structurizr)](#32-c4-system-context-structurizr)
- [4. Solution Strategy](#4-solution-strategy)
- [5. Building Block View](#5-building-block-view)
  - [Third-Party Libraries (`CMakeLists.txt` & `include/`)](#third-party-libraries-cmakeliststxt--include)
- [6. Runtime View](#6-runtime-view)
- [7. Deployment View](#7-deployment-view)
- [8. Cross-cutting Concepts](#8-cross-cutting-concepts)
- [9. Architecture Decisions](#9-architecture-decisions)
- [10. Quality Requirements](#10-quality-requirements)
- [11. Risks and Technical Debts](#11-risks-and-technical-debts)
- [12. Glossary](#12-glossary)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## 1. Introduction and Goals

### 1.1 Requirements Overview

`gh_docs_bot` converts a directory of documentation files (`.md`, `.htm`/`.html`, `.adoc`, `.odt`/`.docx`) using an INI configuration (`config.cfg`) and an Inja HTML template into a static website (`public/` or `dist/`), including automatic sidebar navigation, search index, sitemap, asset copying, and HTML/CSS minification. The repository also provides a reusable composite GitHub Action (`action.yml`) for GitHub Pages.

### 1.2 Quality Goals

| Priority | Quality Goal | Concrete Target / Evidence |
|---|---|---|
| 1 | **Extensibility & Decoupling** | Host binary (`gh_docs_bot`) and 14 plugins (`plugin_*.so`, on macOS `.dylib`) are separated via `IPlugin`/`IRenderer`/`IPluginHost` and loaded at runtime using `dlopen`. |
| 2 | **Reproducibility & Supply-Chain Security** | All `FetchContent` dependencies are pinned to fixed MIT-licensed tags or commit SHAs (`CMakeLists.txt`); releases ship `SHA256SUMS` and CycloneDX/SPDX SBOMs. |
| 3 | **Accessibility & Modern Web** | The Fluid theme uses `light-dark()`, `@layer`, `:focus-visible`, `prefers-reduced-motion`, `@media (forced-colors: active)`, and verified WCAG 1.4.3 contrasts (≥ 4.5:1 across all 10 themes in light & dark mode). |
| 4 | **Fast, Maintainable CI Usage** | `action.yml` downloads prebuilt Linux `x86_64` artifacts instead of compiling on every run; 3-tier version resolution (ADR 0001). |

### 1.3 Stakeholders

- **Authors / Maintainers:** maintain content, themes, plugins, and releases (locally on Linux/macOS and via GitHub Actions).
- **CI Consumers:** integrate `Zheng-Bote/gha_ghpages` via `uses:` into their own deployment workflows.
- **Readers:** consume the generated static documentation website in the browser (including keyboard, screen reader, and mobile usage).

---

## 2. Architecture Constraints

- **Technical:** C++23 (`CMAKE_CXX_STANDARD 23`), CMake ≥ 3.23 (verified under CMake 4.x), POSIX `dlopen`/`dlsym` (`dlfcn.h`), Linux `x86_64` as the official AppImage target (`ubuntu-24.04`), `libcurl` as a system dependency (`find_package(CURL REQUIRED)`).
- **Organizational / Process:** Spec-Driven Development (`sdd`, profile `standard`, language `de`), governed by `constitution.md` and `AGENTS.md`. Changes follow issue, feature branch, and PR; merges, `sdd baseline`, and ADR acceptance are decided by a human.
- **Legal:** MIT License (`LICENSE`), SPDX headers on new source files (REUSE-compatible). For the license discrepancy in the external `rz_wc-lib` repository (`LGPL-3.0` vs. `MIT`), see [docs/notes/web-components-origin.md](../notes/web-components-origin.md).

---

## 3. Context and Scope

### 3.1 Business and Technical Context (D2)

<img src="00-system-context.svg" alt="System Context (D2)" height="800" width="auto">

- **Inputs:** `gh_docs_bot` reads an INI configuration file (`config.cfg`), the recursive content directory (`docs/`), and an HTML template plus static assets from `theme/`.
- **Optional external dependency:** Only when the `asciidoc` plugin is enabled and `.adoc` files are present does `asciidoc_plugin.cpp` invoke the external `asciidoctor` CLI via `popen`.
- **Outputs:** The system writes a fully static website (`public/` or `dist/`) to the local filesystem; the binary itself performs no network deployment.
- **CI integration:** In GitHub Actions, `action.yml` downloads the AppImage, `plugins.tar.gz`, and `SHA256SUMS` from GitHub Releases, executes `gh_docs_bot`, and leaves deployment to GitHub Pages to the calling workflow (e.g. `gh_docs_bot.yml`).

### 3.2 C4 System Context (Structurizr)

<img src="structurizr/SystemContext.svg" alt="C4 System Context" height="800" width="auto">

<img src="structurizr/SystemContext-key.svg" alt="C4 System Context Legend" height="100" width="auto">

*Difference from the D2 view:* The C4 view omits file/storage nodes and focuses on people (`Autor:in`, `Leser:in`), the system in scope, and the directly connected external software systems with protocol/technology annotations. *(Note: diagram labels are currently in German.)*

---

## 4. Solution Strategy

- **Modular Plugin Architecture:** Instead of a monolith, `SiteBuilder` orchestrates a `PluginManager` that loads enabled plugins (`plugin_<name>.so`, on macOS `.dylib`) at runtime. Each file type (`.md`, `.htm`/`.html`, `.adoc`, `.odt`/`.docx`) connects via `IRenderer`; cross-cutting features attach to lifecycle and MD4C event hooks.
- **Event-Driven Markdown Rendering & Stateful CSS Minifier:** TOC and auto-ID generation hook directly into MD4C parser events (no fragile HTML regex). `include/plugins/css_minifier.hpp` replaces regex minification with a stateful scanner using balanced lookahead (preserving descendant combinators before `:`, strings, and `url(...)`).
- **Modern, Zero-Build Fluid Theme:** `theme/fluid/assets/css/` relies on Baseline Widely Available features (`light-dark()`, `@layer`, `oklch()`, `color-mix(in oklab, ...)`, `:focus-visible`, `prefers-reduced-motion`, `@media (forced-colors: active)`) with no CSS build step.
- **Prebuilt Linux `x86_64` Releases:** `.github/workflows/release-appimage.yml` builds and tests the AppImage, `plugins.tar.gz`, and `SHA256SUMS` natively on `ubuntu-24.04` and uploads them automatically on `release: [published]`.

---

## 5. Building Block View

<img src="01-building-blocks.svg" alt="Building Block View Level 1" height="800" width="auto">

- **Host Process (`gh_docs_bot`):** `src/main.cpp` parses the two CLI arguments (`<config_file> <input_dir>`), instantiates `SiteBuilder` (`src/core/site_builder.cpp`), and calls `register_plugins()` and `build()`. `PluginManager` (`include/core/plugin_manager.hpp`) implements `IPluginHost`, manages `dlopen`/`dlclose` handles via RAII, and dispatches hooks to all loaded plugins.
- **Interfaces & Data Model:** `include/core/interfaces.hpp` defines `IPlugin`, `IRenderer`, `IPluginHost`, and the C factory types `create_plugin`/`destroy_plugin`. `include/model/context.hpp` provides `SiteContext`, `PageContext`, and `Header` as pure context structs (`nlohmann::json` for configuration and page metadata).
- **14 Shared-Library Plugins (`src/plugins/`):**
  - *Renderers (4):* `markdown` (`md4c` + `md4c-html`), `html`, `asciidoc` (`asciidoctor` CLI), `office` (`pugixml` + `zip`/bundled `miniz` for ODT/DOCX).
  - *Content Hooks (7):* `toc`, `breadcrumb`, `emoji`, `info`, `mermaid`, `reading_time`, `shortcode`.
  - *Post-Build (3):* `search` (`search.json`), `sitemap` (`sitemap.xml` + directory `index.html`), `minify` (delegates CSS to `include/plugins/css_minifier.hpp`).
- **Themes & Frontend (`theme/`):** Inja templates (`theme/desktop/fluid_template.html` as default), themes (`fluid`, `blue`, `matrix`, `tron`), Fluid CSS (`tokens.css`, `layouts.css`, `fluid.css`), theme JS (`fluid_theme.js`, `fluid_core.js`, `fluid_gallery.js`, `fluid_share.js`, `search.js`), and web components (`rz-*.js`, see [web-components-origin.md](../notes/web-components-origin.md)).
- **Build & Packaging:** `CMakeLists.txt` + `configure/` (generates `include/rz_config.hpp`, manages `FetchContent` and CTest), `create_appimage.sh`, `action.yml`, and `.github/workflows/`.

### Third-Party Libraries (`CMakeLists.txt` & `include/`)

| Library | Integration / Version | Purpose | License |
|---|---|---|---|
| `nlohmann/json` | `FetchContent` `v3.12.0` | JSON context & `search.json` | MIT |
| `mity/md4c` | `FetchContent` `release-0.5.3` | Markdown parser (`md4c`, `md4c-html`) | MIT |
| `Rookfighter/inifile-cpp` | `FetchContent` `7e49789411beba98ca2c98940c40f7ca7e4b23b5` | Parsing `config.cfg` | MIT |
| `zeux/pugixml` | `FetchContent` `v1.16` | XML parsing in the `office` plugin | MIT |
| `kuba--/zip` | `FetchContent` `v0.3.16+miniz.3.1.2` | ZIP extraction (ODT/DOCX, includes `miniz`) | MIT |
| `pantor/inja` | Vendored `include/inja.hpp` | HTML templating | MIT |
| `libcurl` | System package (`find_package(CURL)`) | Build dependency | curl |

---

## 6. Runtime View

<img src="02-build-pipeline.svg" alt="Build Pipeline" height="800" width="auto">

- **1. Initialization:** `SiteBuilder::load_config()` parses `config.cfg` (`template`, `output`, `assets`, `base_path`, `[plugins]` `path`/`enabled`). `register_plugins()` loads each enabled plugin as `plugin_<name>.so` (on macOS `.dylib`) via `dlopen(..., RTLD_NOW)` and invokes `create_plugin(this)`. Then `on_init(site_ctx)` is dispatched, the output directory is recreated, and `assets/` is copied recursively.
- **2. Scan:** `scan_directory()` traverses `source_root` recursively, ignores hidden entries (`.*`) and directories named `assets`, checks supported extensions via `plugin_manager.get_renderer(ext)`, and sorts folders and files alphabetically into `DirNode`.
- **3. Per File:** `process_node()` / `process_file()` invokes `on_before_render(page_ctx)`, renders content via `IRenderer::render(page_ctx)` (for Markdown including `dispatch_md_enter`/`dispatch_md_leave`/`dispatch_md_text`, e.g. for `toc`), runs `on_after_render(page_ctx)`, builds sidebar navigation (`generate_nav_html()`), renders the Inja template, and writes the `.html` file.
- **4. Post-Build:** After the last file, `dispatch(on_post_build)` runs cross-page tasks (`search`, `sitemap`, `minify`).

---

## 7. Deployment View

<img src="03-deployment.svg" alt="Deployment View" height="800" width="auto">

- **Release Build (`.github/workflows/release-appimage.yml`):** Runs natively on `ubuntu-24.04` (`x86_64`) on `release: [published]` and `workflow_dispatch`. The `build` job (`contents: read`) compiles with `gcc-14`/`g++-14`, runs `ctest` and `python3 -m unittest discover -s tests`, creates `SSG_gh_docs_bot-x86_64.AppImage` and `plugins.tar.gz` via `SKIP_BUILD=1 ./create_appimage.sh` (with `APPIMAGE_EXTRACT_AND_RUN=1`, no FUSE required), writes `SHA256SUMS`, and executes a smoke test (`--appimage-extract` + `AppRun`).
- **Publish & SBOM:** On `release: [published]`, the `publish` job (`contents: write`) uploads all three files via `gh release upload ... --clobber`. In parallel, `.github/workflows/sbom.yml` generates CycloneDX and SPDX SBOMs and attaches them to the same release.
- **macOS Build (`.github/workflows/macos-build.yml`):** Builds and tests pull requests on a macOS runner, including a run from the installed tree. No macOS artifacts are published.
- **Consumer Execution (`action.yml`):** Downloads the matching release version per ADR 0001 (`inputs.version` → `github.action_ref` on `v*` tags → `releases/latest/download` on `@main`/`./`), verifies `SHA256SUMS` when present, extracts the AppImage, and launches `AppRun` with `LD_LIBRARY_PATH="$PWD/squashfs-root/usr/lib"`.

---

## 8. Cross-cutting Concepts

- **Security:**
  - `constitution.md` forbids secrets in the repo and requires least privilege in CI workflows (`contents: read` in `build`, `contents: write` only in `publish`), pinned dependencies, and SPDX headers (MIT/REUSE).
  - `action.yml` passes all inputs and `github.action_ref` exclusively through `env:` (no `${{ }}` interpolation in `run:`) and validates `version` against a strict allowlist (`latest` or SemVer tag `vX.Y.Z...`).
  - Static analysis & SBOM: `.github/workflows/quality_security.yml` (CodeQL, Cppcheck, CVE/SBOM via `cdxgen`, Clang-Tidy).
  - `css_minifier.hpp` avoids `std::regex` completely (eliminating catastrophic backtracking).
- **Theming & Accessibility (Fluid Theme):**
  - Explicit cascade layers `@layer reset, tokens, base, layout, components, utilities;` across `tokens.css`, `layouts.css`, and `fluid.css`.
  - Single `light-dark()` mapping on `:root` (works without JS via `prefers-color-scheme`) paired with `<meta name="color-scheme" content="light dark">` and `:root[data-mode="light"|"dark"]`.
  - Contrast tokens (`--color-on-primary`, `--color-on-primary-soft`, `--color-on-primary-dark`, `--color-accent-text`) and status tokens automatically verified at ≥ 4.5:1 (WCAG 1.4.3) across all 10 themes (light & dark).
  - `:focus-visible`, `.visually-hidden` (including `.toggle-input`), `prefers-reduced-motion: no-preference`, `@media (forced-colors: active)`, and `color-mix(in oklab, ...)`.
- **Testing & Quality Assurance:**
  - CTest (`tests/test_minify_css.cpp`): validates `ssg::plugins::minify_css` against selector/declaration colons, nesting, strings, `url(...)`, `calc(...)`, and the real `theme/fluid/assets/css/*.css`.
  - Python `unittest` (`tests/`): `test_fluid_css.py` (12 tests), `test_fluid_css_tokens.py` (9 tests incl. 80 WCAG contrast checks), `test_cmake_deps.py` (5 tests), `test_rz_webcomponents.py` (3 tests incl. `node --check`), `test_release_appimage.py` (5 tests incl. YAML, `bash -n`, and version resolution checks) — 34 Python tests total.
  - SDD checks: `sdd lint` and `sdd gate pre-merge` (profile `standard`).
- **Memory & Lifecycle Management:** In `PluginManager`, `libraries` is declared before `plugins`, so on destruction all plugin instances are destroyed first via their custom deleter (`destroy_plugin`) before the shared libraries are unloaded via `dlclose`.

---

## 9. Architecture Decisions

| ADR | Title | Status | Link |
|---|---|---|---|
| ADR 0001 | Dynamic release version in `action.yml` | `accepted` (locked in `.sdd/adr-lock.json`) | [0001-dynamische-release-version-in-action-yml.md](../adr/0001-dynamische-release-version-in-action-yml.md) |

---

## 10. Quality Requirements

- **Functional Correctness:** Every active PRD criterion (`AC-<n>`) is referenced by at least one test (`SDD-022`/`SDD-025`).
- **Build Stability:** Clean configure and build under CMake 4.x and C++23 (`gcc-14` in CI, `AppleClang` locally on macOS) without `CMAKE_POLICY_VERSION_MINIMUM`.
- **Accessibility:** Text contrast ≥ 4.5:1 across all 10 themes (light & dark), keyboard focus without `outline: none`, and respect for `prefers-reduced-motion` and `forced-colors`.
- **Payload Size:** No unused `tokens.css` copies in the 6 compiled Svelte 5 bundles (~152.5 KB saved in Issue #8).

---

## 11. Risks and Technical Debts

- **Missing Svelte sources for 6 Fluid web components:** `Zheng-Bote/rz_wc-lib` (`v0.2.0`) only contains older versions without `rz-weather`/`rz-environment` and switched to `LGPL-3.0` in commit `95de5bc` (while `package.json` still lists `MIT`). Until backported, the 6 bundles in `theme/fluid/assets/js/` are maintained directly (see [web-components-origin.md](../notes/web-components-origin.md)).
- **`popen()` in the AsciiDoc plugin:** `src/plugins/asciidoc_plugin.cpp:48` invokes `asciidoctor` via `popen(cmd.c_str(), "r")`. For untrusted file paths, shell-free execution or strict escaping should be reviewed.
- **`minify_html` still uses regex:** Unlike `minify_css`, `MinifyPlugin::minify_html` still relies on `std::regex` (e.g. `>\s+<`).
- **Stale files in `src/plugins/`:** Three unreferenced files (`_breadcrumb_plugin copy.cpp`, `_sitemap_plugin copy.cpp`, `_shortcode_plugin.cpp_gemini`) remain in the repository.
- **In-tree generation of `include/rz_config.hpp`:** `configure/CMakeLists.txt` overwrites the tracked `include/rz_config.hpp` file in the source tree on every `cmake` run (e.g. `CMAKE_CXX_COMPILER`).
- **Unused `rz-imagecard.js` & legacy templates:** `theme/fluid/assets/js/rz-imagecard.js`, `theme/desktop/fluid.html`, and `theme/desktop/_fluid_template.html` are not actively wired up.
- **Missing webfonts in the `tron` theme:** `tokens.css` references `"Orbitron", "Inter"`, which are not loaded in `fluid_template.html` (falls back to `sans-serif`).

---

## 12. Glossary

| Term | Meaning |
|---|---|
| **SSG** | Static Site Generator (`gh_docs_bot`). |
| **Inja** | Header-only C++ template engine (`include/inja.hpp`) with Jinja2-like syntax. |
| **MD4C** | C-based, event-driven CommonMark/GFM parser (`md4c`, `md4c-html`). |
| **AppImage** | Portable single-file Linux application format (`SSG_gh_docs_bot-x86_64.AppImage`), executed in CI via `--appimage-extract` without FUSE. |
| **SDD** | Spec-Driven Development — verification tool (`sdd`) for constitution, ADRs, PRDs, tech specs, plans, and `AC-<n>` traceability. |
| **SBOM** | Software Bill of Materials (CycloneDX and SPDX, generated by `sbom.yml`). |
