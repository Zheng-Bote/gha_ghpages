<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.3](#release-223)
- [PRD — Markdown-Plugin: Bilder (`MD_SPAN_IMG`) als `<img>` rendern (`markdown-img-support`)](#prd--markdown-plugin-bilder-md_span_img-als-img-rendern-markdown-img-support)
  - [Problem](#problem)
  - [Ziel](#ziel)
  - [Nutzer](#nutzer)
  - [Umfang](#umfang)
  - [Nicht-Ziele](#nicht-ziele)
  - [Akzeptanzkriterien](#akzeptanzkriterien)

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

# PRD — Markdown-Plugin: Bilder (`MD_SPAN_IMG`) als `<img>` rendern (`markdown-img-support`)

Referenz: GitHub-Issue #19.

## Problem

In `src/plugins/markdown_plugin.cpp` behandeln `MarkdownRenderer::enter_span()` und `leave_span()` ausschließlich `MD_SPAN_EM`, `MD_SPAN_STRONG`, `MD_SPAN_A` und `MD_SPAN_CODE`. `MD_SPAN_IMG` fehlt und fällt in `default: break;`. Dadurch werden alle Markdown-Bilder (`![alt](src)` — SVG, PNG, JPG, WebP usw.) ohne `<img>`-Tag lediglich als Klartext (`<p>alt</p>`) ausgegeben.

## Ziel

Markdown-Bilder (`![alt](src)` und `![alt](src "title")`) werden als valide HTML-`<img>`-Elemente mit sauber escapten `src`-, `alt`- und optionalen `title`-Attributen gerendert, sodass insbesondere co-lokalisierte SVG-Diagramme (z. B. in `docs/architecture/arc42.md`) auf GitHub Pages angezeigt werden.

## Nutzer

- Dokumentations-Autorinnen und -Autoren, die Bilder per Standard-Markdown-Syntax `![alt](src)` einbinden.
- Nutzerinnen und Nutzer von `gh_docs_bot` und der GitHub Action (`action.yml`).

## Umfang

- Behandlung von `MD_SPAN_IMG` in `src/plugins/markdown_plugin.cpp` inkl. `image_nesting_level` im `RenderState`.
- HTML-Escaping für `src`, `alt` und optionales `title` sowie Auswertung von `MD_ATTRIBUTE`-Substrings (`MD_TEXT_NORMAL`, `MD_TEXT_ENTITY`, `MD_TEXT_NULLCHAR`).
- Deny-by-default-Schema-Prüfung für `src` (relative Pfade erlaubt; bei explizitem Schema nur `http`, `https` sowie sichere `data:image/*`-Typen — `javascript:`, `vbscript:`, `data:text/html` und Entity-obfuskierte Schemas werden abgelehnt).
- CTest-Unit-Test `tests/test_markdown_img.cpp` mit echtem `md4c`-Parsing via `MarkdownPlugin`.

## Nicht-Ziele

- Umschreiben relativer Bildpfade oder automatische Bildgrößenberechnung.
- Einführung weiterer fehlender Spans (z. B. `MD_SPAN_DEL`) außerhalb von `MD_SPAN_IMG`.
- Inline-Einbettung von SVG-Dateiinhalten.

## Akzeptanzkriterien

- **AC-1** Einfache Markdown-Bilder `![alt](src)` (inkl. `.svg`, `.png`, relativer Unterpfade und absoluter `https://`-URLs) werden als `<img src="src" alt="alt">` ausgegeben.
- **AC-2** Optionale Bildtitel `![alt](src "title")` werden als `title="title"` ausgegeben; fehlende Titel erzeugen kein leeres `title`-Attribut.
- **AC-3** Sonderzeichen (`<`, `>`, `&`, `"`) in `src`, `alt` und `title` werden HTML-escaped; `MD_ATTRIBUTE`-Substrings (z. B. HTML-Entities) werden korrekt übernommen.
- **AC-4** Verschachtelte Inline-Formatierung im Alt-Text (z. B. `![foo *bar* \`baz\`](x.svg)`) und verschachtelte Bilder erzeugen keine HTML-Tags innerhalb von `alt="..."`, sondern reinen escapten Alt-Text.
- **AC-5** Unsichere URL-Schemas in `src` (`javascript:`, `vbscript:`, `data:text/html`, auch mit Groß-/Kleinschreibung oder führenden Leerzeichen/Steuerzeichen) werden nicht als `src` ausgegeben (kein `<img>`-Tag).
- **AC-6** `plugin_markdown` und das neue CTest-Target `test_markdown_img` kompilieren unter C++23 (`-Wall -Wextra -Wpedantic`), und `ctest`, `python3 -m unittest discover -s tests`, `sdd lint` sowie `sdd gate pre-merge` laufen ohne Fehler und Warnungen durch.
