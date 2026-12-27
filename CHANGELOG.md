<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

- [Changelog](#changelog)
  - [[Unreleased]](#unreleased)
  - [[2.3.0] - 2026-12-27](#230---2026-12-27)
    - [Added](#added)
    - [Changed](#changed)
  - [[2.2.3] - 2026-12-18](#223---2026-12-18)
    - [Fixed](#fixed)
    - [Changed](#changed-1)
  - [[2.2.2] - 2026-12-18](#222---2026-12-18)
    - [Added](#added-1)
    - [Changed](#changed-2)
    - [Fixed](#fixed-1)
    - [Removed](#removed)
  - [[2.1.0] - 2026-02-08](#210---2026-02-08)
    - [Changed](#changed-3)
  - [[2.0.0] - 2026-02-04](#200---2026-02-04)
  - [[1.9.0] - 2026-02-01](#190---2026-02-01)
    - [Added](#added-2)
  - [[1.8.0] - 2026-01-13](#180---2026-01-13)
    - [Added](#added-3)
  - [[1.0.0] - 2026-01-12](#100---2026-01-12)
    - [Added](#added-4)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.3.0] - 2026-12-27

### Added

- **macOS support for local builds (`macos-support`, PR #23 / #22):** The plugin suffix now comes from CMake (`.dylib` on macOS, `.so` on Linux), and installed plugins find their libraries through a relative RPATH on macOS. New CTest `smoke_plugins` loads all 14 plugins and renders a page; `.github/workflows/macos-build.yml` runs it on macOS for every pull request.

### Changed

- **`theme/fluid/fluid.cfg`:** Paths are now relative to the repository root instead of absolute paths of one machine.
- **Images in the Fluid theme:** Images no longer overflow the content area (`max-width: 100%`) and keep their aspect ratio when no `height` is set.
- **Code font size in the Fluid theme:** Inline code and code blocks use the new token `--code-font-size` (default `--font-size-small`).

## [2.2.3] - 2026-12-18

### Fixed

- **Markdown image rendering (`markdown-img-support`, PR #20 / #19):** Added `MD_SPAN_IMG` handling in `src/plugins/markdown_plugin.cpp` so Markdown images (`![alt](src)` and optional `title`) render as `<img>` elements instead of plain alt text, with `image_nesting_level` flattening, HTML attribute escaping (`MD_ATTRIBUTE` entities preserved), deny-by-default URL scheme validation (blocking `javascript:`, `vbscript:`, `data:text/html`, and entity-obfuscated schemes), and the new `test_markdown_img` CTest target.

### Changed

- **GitHub Actions Node 24 runtime (PR #18):** Bumped `actions/checkout` to `v7`, `actions/upload-artifact` to `v7`, and `actions/download-artifact` to `v8` across active workflows (`release-appimage.yml`, `gh_docs_bot.yml`, `quality_security.yml`, `sbom.yml`) and updated `tests/test_release_appimage.py`.

## [2.2.2] - 2026-12-18

### Added

- **Co-located static document assets (`copy-doc-assets`, PR #15 / #14):** `include/core/doc_assets.hpp` copies allowed regular media files (`.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.avif`, `.svg`, `.ico`, `.pdf`, case-insensitive) from `docs/` to `output_root` preserving relative paths and skipping hidden entries, `assets/`, nested `output_root`, and symlinks. Directories without renderable files are omitted from sidebar navigation.
- **Automated Linux `x86_64` AppImage release workflow (`release-appimage-ci`, PR #12 / #11, ADR 0001):** Added `.github/workflows/release-appimage.yml` to build, test, smoke-test, and upload `SSG_gh_docs_bot-x86_64.AppImage`, `plugins.tar.gz`, and `SHA256SUMS` on published releases (with `workflow_dispatch` dry-run support).
- **Dynamic release version resolution in `action.yml` (PR #12, ADR 0001):** Optional `version` input (`latest` or SemVer tag); defaults to `github.action_ref` on `v*` tags and `latest` otherwise.
- **Architecture documentation and diagrams (PR #13):** Added bilingual `arc42` documentation (`docs/architecture/arc42.md`, `docs/architecture/arc42_en.md`), D2/TALA architecture diagrams (`docs/architecture/00-system-context` through `03-deployment`), Structurizr C4 system context (`docs/architecture/structurizr/`), and the overview SVG (`docs/diagrams/architecture.svg`).
- **Automated tests (CTest & Python `unittest`):** Added C++23 CTest targets (`test_minify_css`, `test_copy_doc_assets`) and 34 Python verification tests under `tests/`.
- **Spec-Driven Development (`sdd`):** Adopted `sdd` configuration, `constitution.md`, `AGENTS.md`, `GEMINI.md`, and `docs/adr/0001-dynamische-release-version-in-action-yml.md`.

### Changed

- **CMake 4.x compatibility (`cmake-4-compat`, PR #5 / #4):** Pinned and updated `FetchContent` dependencies (`nlohmann_json` `v3.12.0`, `md4c` `release-0.5.3`, `inifile-cpp`, `pugixml` `v1.16`, `libzip` `v0.3.16+miniz.3.1.2`), removed unused `miniz`, and linked `nlohmann_json::nlohmann_json` explicitly to all 14 plugins.
- **Fluid UI CSS tokens & cascade (`fluid-css-tokens`, PR #9 / #7):** Consolidated tokens with `light-dark()`, improved contrast values, and introduced `@layer` ordering.
- **Web Components embedded CSS (`rz-webcomponents-css-sync`, PR #10 / #8):** Cleaned embedded styles across `rz-*.js` bundles, removed duplicate `copy` files, and documented component provenance and licensing in `docs/notes/web-components-origin.md`.
- **README (`README.md`, PR #13):** Updated to reflect the C++23/plugin architecture, `action.yml` inputs, local build/test steps, and documentation links.

### Fixed

- **CSS minifier safety (`minify-css-safety`, PR #6 / #2):** Replaced the regex-based CSS minifier with a stateful scanner (`include/plugins/css_minifier.hpp`) that preserves descendant combinators, pseudo-selectors, strings, and nested rules.
- **Fluid UI CSS fixes (`fluid-css-fixes`, PR #3 / #1):** Fixed CSS syntax issues, cascade conflicts, accessibility, and reduced-motion handling.
- **Markdown TOC cleanup (PR #16):** Removed unwanted `doctoc`-generated TOC blocks across `docs/**/*.md` and 5 root/project Markdown files (restoring YAML frontmatter and ADR 0001 lock integrity).

### Removed

- Outdated `linuxdeploy-x86_64.AppImage` and `linuxdeploy-plugin-qt-x86_64.AppImage` binaries, unused `theme/fluid/assets/css/tokens copy.css`, and legacy `docs/architecture/overview.htm` / `docs/architecture/update_v2.md`.

## [2.1.0] - 2026-02-08

### Changed

- Performance improvements.

## [2.0.0] - 2026-02-04

- Tagged release (no separate GitHub release notes published; see comparison link below).

## [1.9.0] - 2026-02-01

### Added

- Convert Markdown and `.htm` files into HTML5 templates with optional per-page Table of Contents (ToC) and selectable example styles.

## [1.8.0] - 2026-01-13

### Added

- Parsing of Markdown (`.md`) and `.htm` body snippets.
- Theme support with custom HTML templates and optional assets (CSS, images, JS), including Blue (dark/light mode), Matrix, and Tron.

## [1.0.0] - 2026-01-12

### Added

- Initial release of `gh_docs_bot`, a C++ Static Site Generator packaged as a reusable GitHub Action to build and deploy static documentation websites from Markdown files.

[Unreleased]: https://github.com/Zheng-Bote/gha_ghpages/compare/v2.3.0...HEAD
[2.3.0]: https://github.com/Zheng-Bote/gha_ghpages/compare/v2.2.3...v2.3.0
[2.2.3]: https://github.com/Zheng-Bote/gha_ghpages/compare/v2.2.2...v2.2.3
[2.2.2]: https://github.com/Zheng-Bote/gha_ghpages/compare/v2.1.0...v2.2.2
[2.1.0]: https://github.com/Zheng-Bote/gha_ghpages/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/Zheng-Bote/gha_ghpages/compare/v1.9.0...v2.0.0
[1.9.0]: https://github.com/Zheng-Bote/gha_ghpages/compare/v1.8.0...v1.9.0
[1.8.0]: https://github.com/Zheng-Bote/gha_ghpages/compare/v1.0.0...v1.8.0
[1.0.0]: https://github.com/Zheng-Bote/gha_ghpages/releases/tag/v1.0.0
