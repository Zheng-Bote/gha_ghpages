<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.2](#release-222)
- [PRD — Fluid CSS: Bugs, Kaskade und Barrierefreiheit beheben (`fluid-css-fixes`)](#prd--fluid-css-bugs-kaskade-und-barrierefreiheit-beheben-fluid-css-fixes)
  - [Problem](#problem)
  - [Ziel](#ziel)
  - [Nutzer](#nutzer)
  - [Umfang](#umfang)
  - [Nicht-Ziele](#nicht-ziele)
  - [Akzeptanzkriterien](#akzeptanzkriterien)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: fluid-css-fixes
status: archived
archive-after:
touches:
  - theme/fluid/assets/css/**
  - theme/desktop/fluid_template.html
  - tests/**
release: 2.2.2
---

# PRD — Fluid CSS: Bugs, Kaskade und Barrierefreiheit beheben (`fluid-css-fixes`)

## Problem

Die statische Prüfung von `theme/fluid/assets/css/` (siehe [data/analyse.md](../../../data/analyse.md)) hat konkrete CSS-Syntaxfehler, unbeabsichtigte Kaskaden-Überschreibungen sowie kritische Barrierefreiheits- und Darstellungsfehler im Fluid-Theme aufgedeckt:

- Einzelne Regeln werden von Browsern verworfen oder sind wirkungslos (doppelte Timing-Function in `transition`, `font-display` außerhalb von `@font-face`, `img:empty::before`, gequotetes `"ui-monospace"`).
- Der `.gallery`-Selektor hebt dauerhaft den gesamten Container an; `ul[class^="toc-level-"]` löscht das linke Padding des Inhaltsverzeichnisses; auf Mobile erbt `.sidebar` `overflow-y: hidden` und `white-space: nowrap` aus einer horizontalen Scroll-Regel.
- Tastatur- und Assistive-Technology-Nutzer sind blockiert: `.toggle-input { display: none; }` entfernt den Switch aus der Tab-Reihenfolge, Fokus-Indikatoren nutzen `outline: none` ohne gleichwertigen Ersatz (u. a. `.search-list a:focus`), Tooltips öffnen nur per `:hover`, dekorative `::before`-Zeichen werden vorgelesen und `prefers-reduced-motion` fehlt vollständig.
- `color-scheme` auf `:root` wird bei manuellem Light/Dark-Override nicht synchronisiert, `<meta name="color-scheme">` fehlt im Template, und `color-mix(in oklch, ...)` kann bei sehr niedrig gesättigten Hintergründen in Chromium einen rötlich-pinken Farbstich erzeugen.

## Ziel

Nach der Umsetzung sind alle konkreten Bugs, Kaskadenkonflikte und die vordringlichen Barrierefreiheits-, Motion- und `color-mix`-Probleme im Fluid-Theme behoben — ohne das visuelle Gesamtdesign oder die bestehende Token-Struktur umzubauen. Eine automatisierte Testdatei unter `tests/` sichert alle Akzeptanzkriterien gegen Regressionen und gegen die Eigenheit des Regex-CSS-Minifiers ab.

**Browser-Support-Ziel:** Baseline Widely Available (`:focus-visible`, `:is()`, `color-scheme`, `prefers-reduced-motion`, `color-mix(in oklab, ...)`).

## Nutzer

- Leserinnen und Leser der mit `gh_docs_bot` erzeugten Dokumentationsseiten (inkl. Tastatur-, Screenreader- und Mobile-Nutzung sowie `prefers-reduced-motion`).
- Maintainer und Theme-Autoren von `gha_ghpages`.

## Umfang

- Behebung der Syntax-, Selektor- und Kaskadenfehler in `theme/fluid/assets/css/fluid.css`, `theme/fluid/assets/css/layouts.css` und `theme/fluid/assets/css/tokens.css`.
- Synchronisation von `color-scheme` in `tokens.css` sowie Ergänzung von `<meta name="color-scheme">` und Korrektur von `data-theme="auto"` in `theme/desktop/fluid_template.html`.
- Umstellung von `color-mix(in oklch, ...)` auf `in oklab`.
- Barrierefreiheits- und Motion-Fixes (`:focus-visible`, `.visually-hidden` für `.toggle-input`, Tooltip `:focus-within`, Klickziele/Mindestgrößen, dekorativer `content` mit leerem Alt-Text, `prefers-reduced-motion`, Compositor-Hover in der Sidebar).
- Automatisierte statische Prüfungen unter `tests/test_fluid_css.py` mit direkter Referenz auf jede Kennung.

## Nicht-Ziele

- Umstellung der Theme-Tokens auf `light-dark()`, Kontrast-Überarbeitung, Forced Colors Mode, Preview-Card-Abgleich, Entfernung von Regel-Duplikaten, Vereinheitlichung von `.active`/`.is-active` und Einführung von `@layer` (eigenes Folge-Feature `fluid-css-tokens`).
- Änderung am C++-Minifier `src/plugins/minify_plugin.cpp` (eigenes Folge-Feature).
- Neubau oder Synchronisation der gebundelten Web-Components `theme/fluid/assets/js/rz-*.js` (eigenes Folge-Feature).
- Anpassung der älteren Template-Varianten `theme/desktop/fluid.html` und `theme/desktop/_fluid_template.html`.
- Nachladen externer Webfonts (`Orbitron`/`Inter` für das `tron`-Theme).

## Akzeptanzkriterien

- **AC-1** In `theme/fluid/assets/css/fluid.css` enthält `ul[class^="toc-level-"] a` keine doppelte Timing-Function (`var(--transition-fast)` zusammen mit `ease`) und kein `all` in `transition`; stattdessen werden konkrete Properties (`color`, `opacity`, `transform`) animiert.
- **AC-2** In `theme/fluid/assets/css/fluid.css` existiert kein `font-display` außerhalb von `@font-face`, kein wirkungsloser `@starting-style`-Block auf `html`/`body` und keine `img:empty::before`-Regel mit hartkodiertem `color: red` oder `content: "Image not available"`.
- **AC-3** In `theme/fluid/assets/css/fluid.css` zielen die Cursor- und Hover-Regeln der Galerie ausschließlich auf die `figure`-Elemente (`:is(.gallery, .gallery-2) figure` und `:is(.gallery, .gallery-2) figure:hover`), nicht auf den `.gallery`-Container selbst.
- **AC-4** In `theme/fluid/assets/css/tokens.css` wird das generische Keyword `ui-monospace` ohne Anführungszeichen verwendet; in `theme/fluid/assets/css/layouts.css` verwendet `hr` `border: 0` und `border-block-start: 1px solid var(--border)` statt `0.01em`.
- **AC-5** In `theme/fluid/assets/css/fluid.css` überschreibt `ul[class^="toc-level-"]` (`padding-left: 0`) weder das linke Padding von `ul.toc-level-2` noch das von `.toc-level-3`/`.toc-level-4`; im Matrix-Override von `ul.toc-level-2` steht kein redundantes `border-left-width: 1px` direkt vor `border: 1px dashed`.
- **AC-6** In `theme/fluid/assets/css/layouts.css` setzt `.site-footer` kein unbeabsichtigtes `border-bottom` (nur `border-top`); unter `@media (max-width: 899px)` behält `.sidebar` in `theme/fluid/assets/css/fluid.css` kein blockierendes `overflow-y: hidden` oder `white-space: nowrap`; `.table` nutzt `border-collapse: separate` und `border-spacing: 0` statt `border-collapse: collapse`.
- **AC-7** In `theme/fluid/assets/css/tokens.css` ist das ungenutzte `--mode-auto` entfernt; `:root[data-mode="light"]` setzt `color-scheme: light` und `:root[data-mode="dark"]` setzt `color-scheme: dark`. In `theme/desktop/fluid_template.html` ist `<meta name="color-scheme" content="light dark">` vorhanden und `data-theme="auto"` durch `data-theme="blue2"` (passend zum Default in `theme/fluid/assets/js/fluid_theme.js`) ersetzt.
- **AC-8** Alle `color-mix()`-Aufrufe in `theme/fluid/assets/css/fluid.css` verwenden `in oklab` statt `in oklch`.
- **AC-9** `.field-control`, `.select-control` und `.search-list a` definieren einen sichtbaren Fokus-Indikator über `:focus-visible` mit `outline` und `outline-offset` (kein nacktes `outline: none` ohne gleichwertigen Fokus-Rahmen). `.tooltip-content` wird neben `:hover` auch bei `:focus-within` sichtbar.
- **AC-10** `.toggle-input` verwendet nicht mehr `display: none`, sondern bleibt per `.visually-hidden`-Regel (z. B. `clip-path: inset(50%)`) fokussierbar und im Accessibility-Tree, ergänzt um einen Fokus-Indikator auf `.toggle-input:focus-visible + .toggle`. `.btn-icon` und `.page-btn` verwenden `min-inline-size`/`min-block-size` statt starrer `width`/`height`; `.input-checkbox`, `.input-radio` und `.toggle` erreichen mindestens `24px` (`1.5rem`) Zielgröße unter `@media (pointer: coarse)` (und `.toggle` hat mindestens `1.5rem` Höhe).
- **AC-11** Dekorative `::before`-Zeichen (`.brief::before`, `ul[class^="toc-level-"] a::before` inkl. Matrix-Override) enthalten leeren Alt-Text mit vorangestellter Fallback-Zeile (z. B. `content: "» "; content: "» " / "";`). `@view-transition`, `html { scroll-behavior: smooth; }`, `fadeInTab` und räumliche `translate`-Hover-Bewegungen sind über `@media (prefers-reduced-motion: no-preference)` abgesichert. `.sidebar .nav-list li a:hover` nutzt `transform: translateX(...)` statt `padding-left`.
- **AC-12** Keine der drei aktiven CSS-Dateien (`tokens.css`, `layouts.css`, `fluid.css`) enthält einen Nachfahren-Kombinator direkt vor einem Pseudo-Selektor (Leerzeichen vor `:`), der durch `src/plugins/minify_plugin.cpp` zusammengezogen würde; Klammern und Kommentare bleiben valide.
