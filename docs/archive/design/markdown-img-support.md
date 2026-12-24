<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.3](#release-223)
- [Tech Spec — Markdown-Plugin: Bilder (`MD_SPAN_IMG`) als `<img>` rendern (`markdown-img-support`)](#tech-spec--markdown-plugin-bilder-md_span_img-als-img-rendern-markdown-img-support)
  - [Architektur](#architektur)
  - [Schnittstellen](#schnittstellen)
  - [Datenmodell](#datenmodell)
  - [Umsetzung der Akzeptanzkriterien](#umsetzung-der-akzeptanzkriterien)
  - [Sicherheit](#sicherheit)
  - [Offene Punkte](#offene-punkte)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: markdown-img-support
status: archived
archive-after:
touches:
  - src/plugins/markdown_plugin.cpp
  - CMakeLists.txt
  - tests/**
release: 2.2.3
---

# Tech Spec — Markdown-Plugin: Bilder (`MD_SPAN_IMG`) als `<img>` rendern (`markdown-img-support`)

Setzt das PRD `docs/prd/markdown-img-support.md` um. Die Verfassung hat Vorrang; diese Tech Spec darf sie präzisieren, nie lockern.

## Architektur

Alle Änderungen bleiben lokal in `src/plugins/markdown_plugin.cpp` (`MarkdownRenderer`). `RenderState` wird um `int image_nesting_level = 0` und `bool image_open = false` erweitert — analog zum Standardmuster von `md4c-html`.

Hilfsfunktionen (statisch in `MarkdownRenderer`):
- `append_escaped_html(out, text, size)` — escapet `<`, `>`, `&`, `"` (wird sowohl von `text()` als auch von `append_md_attribute()` genutzt).
- `append_md_attribute(out, attr)` — iteriert über `attr.substr_offsets` / `attr.substr_types` und behandelt `MD_TEXT_NULLCHAR` (`\xEF\xBF\xBD`), `MD_TEXT_ENTITY` (direkt ohne Doppel-Escaping) sowie alle übrigen Substrings (HTML-escaped).
- `is_safe_image_src(attr)` — prüft `attr` nach Entfernen von ASCII-Whitespace/Steuerzeichen (`<= 0x20`) und Lowercasing. Tritt `:` vor `/`, `?` oder `#` auf, wird das Schema geprüft: zulässig sind ausschließlich `http`, `https` sowie `data:image/{png,jpeg,gif,webp,avif}`. Relative Pfade ohne Schema bleiben unverändert erlaubt.

Für den Unit-Test `tests/test_markdown_img.cpp` wird `src/plugins/markdown_plugin.cpp` direkt mitkompiliert und gegen `md4c` sowie `nlohmann_json::nlohmann_json` gelinkt, sodass der reale `MarkdownPlugin` ohne `.so`-Loader getestet wird.

## Schnittstellen

Keine Änderungen an `IPlugin`, `IRenderer`, `PageContext` oder CLI/Action-Parametern.

## Datenmodell

Keine Änderungen.

## Umsetzung der Akzeptanzkriterien

| AC | Umsetzung | Test |
|---|---|---|
| AC-1 | `MD_SPAN_IMG` in `enter_span()` / `leave_span()` | `TEST(MarkdownImg, RendersBasicImages)` |
| AC-2 | Optionales `title`-Attribut in `leave_span()` | `TEST(MarkdownImg, RendersOptionalTitle)` |
| AC-3 | `append_escaped_html()` + `append_md_attribute()` | `TEST(MarkdownImg, EscapesAttributesAndPreservesEntities)` |
| AC-4 | `image_nesting_level` in `enter_span()`, `leave_span()` und `text()` | `TEST(MarkdownImg, FlattensNestedFormattingInAlt)` |
| AC-5 | `is_safe_image_src()` + `image_open` in `enter_span()`, `leave_span()`, `text()` | `TEST(MarkdownImg, RejectsUnsafeSchemes)` |
| AC-6 | `test_markdown_img` in `CMakeLists.txt` (`-Wall -Wextra -Wpedantic`) | CMake/CTest/unittest/SDD-Gate |

## Sicherheit

- **Deny-by-default bei URL-Schemas:** Nur explizit erlaubte Schemas (`http`, `https`, sichere Raster-`data:image/*`) sowie relative URLs werden zugelassen. `javascript:`, `vbscript:`, `data:text/html` und Entity-obfuskierte Schemas (z. B. `&#106;avascript:`) werden abgewiesen; es wird weder ein `<img>`-Tag noch der Inhalt ausgegeben.
- **Attribute-Injection-Schutz:** Alle `src`-, `alt`- und `title`-Inhalte (inkl. rohem HTML `MD_TEXT_HTML` innerhalb von `alt`) werden HTML-escaped.
- **Kein Plugin-Hook-Leak im `alt`-Attribut:** Solange `image_nesting_level > 0`, umgeht `text()` `dispatch_md_text()`, damit andere Plugins keine Tags in ein offenes `alt="..."`-Attribut schreiben.

## Offene Punkte

- Keine.
