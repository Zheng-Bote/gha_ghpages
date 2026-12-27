# GitHub Action for GitHub Pages — `gh_docs_bot`

![License](https://img.shields.io/badge/license-MIT-green.svg)
  <a href="#linux">
    <img src="https://img.shields.io/badge/Linux-x86__64_%7C_AppImage-FCC624?logo=linux&logoColor=black" alt="Linux">
  </a>
  <a href="#macos">
    <img src="https://img.shields.io/badge/macOS-Apple_Clang-000000?logo=apple&logoColor=white" alt="macOS">
  </a>
[![GitHub release (latest by date)](https://img.shields.io/github/v/release/Zheng-Bote/gha_ghpages?logo=GitHub)](https://github.com/Zheng-Bote/gha_ghpages/releases)

**`gh_docs_bot`** is a C++23 Static Site Generator (SSG, `CMakeLists.txt` version `2.3.0`) with 14 dynamically loaded shared-library plugins and a reusable composite GitHub Action (`action.yml`). It converts Markdown, HTML fragments, AsciiDoc, and Office files (ODT/DOCX) into a static documentation website with automatic navigation, search index, sitemap, and the modern Fluid UI theme.

---

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

- [Features](#features)
- [Architecture](#architecture)
- [Included Plugins](#included-plugins)
- [Status](#status)
- [Usage (GitHub Action)](#usage-github-action)
  - [Inputs (`action.yml`)](#inputs-actionyml)
- [Local Build & Tests](#local-build--tests)
- [Documentation](#documentation)
- [License](#license)
- [Author](#author)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---

## Features

- **C++23 Core & Dynamic Plugins:** Modular host (`gh_docs_bot`) plus 14 shared-library plugins (`plugin_*.so` on Linux, `plugin_*.dylib` on macOS) loaded at runtime via `dlopen`.
- **Multi-Format Support:** Markdown (`md4c`), HTML fragments, AsciiDoc (via optional `asciidoctor` CLI), and ODT/DOCX (`pugixml` + `kuba--/zip`).
- **Prebuilt Linux `x86_64` Releases:** `.github/workflows/release-appimage.yml` builds and smoke-tests `SSG_gh_docs_bot-x86_64.AppImage`, `plugins.tar.gz`, and `SHA256SUMS` natively on `ubuntu-24.04`.
- **Dynamic Version Resolution (`action.yml`):** Supports an optional `version` input; pinned callers (`@vX.Y.Z`) automatically receive the matching release, while `@main` falls back to `releases/latest/download` with `SHA256SUMS` verification (see [ADR 0001](docs/adr/0001-dynamische-release-version-in-action-yml.md)).
- **Modern Fluid UI Theme:** 10 themes using `light-dark()`, CSS Cascade Layers (`@layer`), `oklch()`, `color-mix(in oklab, ...)`, WCAG-checked contrasts (≥ 4.5:1), `:focus-visible`, `prefers-reduced-motion`, and `@media (forced-colors: active)`.
- **Flexible Templating:** Uses [Inja](https://github.com/pantor/inja) (`include/inja.hpp`).
- **Stateful CSS Minifier:** `include/plugins/css_minifier.hpp` minifies CSS without `std::regex`, preserving strings, `url(...)`, `calc(...)`, nested CSS, and descendant spaces before pseudo-selectors.
- **Security & SBOMs:** Pinned MIT-licensed `FetchContent` dependencies (CMake 4.x compatible), CodeQL, Cppcheck, Clang-Tidy, and CycloneDX/SPDX SBOM generation on releases.

## Architecture

![Architecture](docs/diagrams/architecture.svg)

Full architecture documentation (arc42, D2/TALA diagrams, and Structurizr C4 System Context) lives in [docs/architecture/arc42.md](docs/architecture/arc42.md) and [docs/architecture/README.md](docs/architecture/README.md).

## Included Plugins

| Name | Role | Description |
| :--- | :--- | :--- |
| `markdown` | Renderer | Renders `.md` files using `md4c` / `md4c-html` with event hooks |
| `html` | Renderer | Injects `.htm` / `.html` content fragments |
| `asciidoc` | Renderer | Renders `.adoc` files via the optional `asciidoctor` CLI |
| `office` | Renderer | Parses `.odt` / `.docx` files via `pugixml` and `kuba--/zip` |
| `toc` | Hook | Generates Table of Contents and auto-ID headings via MD4C hooks |
| `breadcrumb` | Hook | Generates breadcrumb navigation HTML |
| `emoji` | Hook | Replaces emoji shortcodes with HTML entities |
| `info` | Hook | Processes GFM-style alerts and info boxes |
| `mermaid` | Hook | Renders `mermaid` code blocks for client-side diagrams |
| `reading_time` | Hook | Estimates reading time for long content |
| `shortcode` | Hook | Processes shortcode syntax |
| `search` | Post-Build | Generates `search.json` for client-side search |
| `sitemap` | Post-Build | Generates `sitemap.xml` and folder-based `index.html` files |
| `minify` | Post-Build | Minifies generated HTML and CSS (via `css_minifier.hpp`) |

## Status

[![Build & Release AppImage](https://github.com/Zheng-Bote/gha_ghpages/actions/workflows/release-appimage.yml/badge.svg)](https://github.com/Zheng-Bote/gha_ghpages/actions/workflows/release-appimage.yml)
[![C++ Quality & Security](https://github.com/Zheng-Bote/gha_ghpages/actions/workflows/quality_security.yml/badge.svg)](https://github.com/Zheng-Bote/gha_ghpages/actions/workflows/quality_security.yml)
[![Release SBOM](https://github.com/Zheng-Bote/gha_ghpages/actions/workflows/sbom.yml/badge.svg)](https://github.com/Zheng-Bote/gha_ghpages/actions/workflows/sbom.yml)
[![Manual gh_docs_bot Build](https://github.com/Zheng-Bote/gha_ghpages/actions/workflows/gh_docs_bot.yml/badge.svg)](https://github.com/Zheng-Bote/gha_ghpages/actions/workflows/gh_docs_bot.yml)

## Usage (GitHub Action)

`action.yml` downloads the prebuilt Linux `x86_64` AppImage and `plugins.tar.gz` from GitHub Releases (no compilation inside your workflow), verifies `SHA256SUMS` when present, and generates the static site:

```yaml
- name: Build and Generate Site
  uses: Zheng-Bote/gha_ghpages@main # or pin a release tag, e.g. @v2.3.0
  with:
    template: "theme/desktop/fluid_template.html"
    assets: "theme/fluid/assets"
    output: "public"
    docs: "docs"
    base_path: "https://zheng-bote.github.io/gha_ghpages/"
    toc: "true"
    # version: "v2.3.0" # optional override ('latest' or SemVer tag)
```

### Inputs (`action.yml`)

| Input | Required | Default | Description |
| :--- | :--- | :--- | :--- |
| `template` | no | `theme/desktop/fluid_template.html` | Path to the Inja HTML template |
| `assets` | no | `theme/fluid/assets` | Directory containing CSS, JS, and image assets |
| `output` | no | `public` | Output directory for generated HTML |
| `docs` | no | `docs` | Input directory with documentation files |
| `base_path` | no | `""` | Base path / URL for the generated site |
| `toc` | no | `"true"` | Enable Table of Contents |
| `version` | no | `""` | Release tag (e.g. `v2.3.0`) or `latest`; defaults to `github.action_ref` on `v*` tags, otherwise `latest` |

## Local Build & Tests

Requires a C++23 compiler (e.g. GCC 14 or Clang), CMake ≥ 3.23 (compatible with CMake 4.x), and `libcurl` development headers. Python 3 (stdlib) and Node.js are used for the static/JS tests.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON
cmake --build build --parallel
ctest --test-dir build --output-on-failure
python3 -m unittest discover -s tests -v
```

On macOS, the Xcode Command Line Tools (`xcode-select --install`) and `brew install cmake` are sufficient; `libcurl` is part of the macOS SDK. The AsciiDoc plugin additionally needs `brew install asciidoctor`.

Run the generator locally from the repository root (paths in `fluid.cfg` are relative to it):

```sh
./build/gh_docs_bot theme/fluid/fluid.cfg docs
```

*(Note: Prebuilt releases and `action.yml` are Linux `x86_64` only; on macOS, build from source. For Linux `x86_64` AppImage packaging, run `./create_appimage.sh` on Linux or trigger the `release-appimage.yml` GitHub Actions workflow.)*

## Documentation

- **Architecture (arc42):** [EN](docs/architecture/arc42_en.md) · [DE](docs/architecture/arc42.md)
- **Architecture Diagrams (D2 & C4 Index):** [docs/architecture/README.md](docs/architecture/README.md)
- **Constitution & SDD Rules:** [constitution.md](constitution.md) · [AGENTS.md](AGENTS.md)
- **User Guide:** [docs/howtos/User_Guide_v2.md](docs/howtos/User_Guide_v2.md)
- **Run Locally:** [docs/howtos/SSG_locally.md](docs/howtos/SSG_locally.md)
- **GitHub Action How-To:** [docs/howtos/Github_Action.htm](docs/howtos/Github_Action.htm)
- **Plugin Dev Guide:** [docs/development/Plugin_dev_guide.md](docs/development/Plugin_dev_guide.md)
- **Web Components Origin & Rebuild:** [docs/notes/web-components-origin.md](docs/notes/web-components-origin.md)
- **Published Documentation:** [GitHub Pages](https://zheng-bote.github.io/gha_ghpages/)

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for details.

Copyright (c) 2026 ZHENG Robert

## Author

[![Zheng Robert - Core Development](https://img.shields.io/badge/Github-Zheng_Robert-black?logo=github)](https://www.github.com/Zheng-Bote)
