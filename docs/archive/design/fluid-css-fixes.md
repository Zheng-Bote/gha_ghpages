<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.2](#release-222)
- [Tech Spec — Fluid CSS: Bugs, Kaskade und Barrierefreiheit beheben (`fluid-css-fixes`)](#tech-spec--fluid-css-bugs-kaskade-und-barrierefreiheit-beheben-fluid-css-fixes)
  - [Architektur](#architektur)
  - [Schnittstellen](#schnittstellen)
  - [Datenmodell](#datenmodell)
  - [Umsetzung der Akzeptanzkriterien](#umsetzung-der-akzeptanzkriterien)
  - [Sicherheit](#sicherheit)
  - [Offene Punkte](#offene-punkte)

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

# Tech Spec — Fluid CSS: Bugs, Kaskade und Barrierefreiheit beheben (`fluid-css-fixes`)

Setzt das PRD `docs/prd/fluid-css-fixes.md` um. Die Verfassung (`constitution.md`) hat Vorrang; diese Tech Spec darf sie präzisieren, nie lockern.

## Architektur

Betroffen ist ausschließlich die Schicht **Themes & Frontend** (`theme/fluid/assets/css/`, `theme/desktop/fluid_template.html`) sowie eine neue statische Testsuite unter `tests/test_fluid_css.py`.

Die bestehende Ladereihenfolge in `theme/desktop/fluid_template.html` bleibt unverändert:
1. `theme/fluid/assets/css/tokens.css` (Design-Tokens, Theme-Paletten, `color-scheme`)
2. `theme/fluid/assets/css/layouts.css` (App-Shell, Header, Footer, Sidebar, `<hr>`)
3. `theme/fluid/assets/css/fluid.css` (Basis, Komponenten, Utilities)

Es werden keine C++-Dateien, Plugin-Schnittstellen (`include/core/interfaces.hpp`), Build-Skripte oder `action.yml`-Inputs verändert.

**Wichtige Nebenbedingung (Minifier):** `src/plugins/minify_plugin.cpp` entfernt per Regex alle Leerzeichen um `{ } : ; ,` (`\s*([{}:;,])\s*`). Daher dürfen in den CSS-Dateien keine Selektoren mit einem Nachfahren-Kombinator direkt vor einem Doppelpunkt (z. B. `.parent :focus-visible` oder `.parent :is(...)`) entstehen. Stattdessen stehen Pseudo-Klassen am Selektor-Anfang (`:is(...)`) oder direkt am Element (`a:focus-visible`).

## Schnittstellen

- **DOM / Attribute:** In `theme/desktop/fluid_template.html` wird `<meta name="color-scheme" content="light dark">` ergänzt und `data-theme="auto"` auf `data-theme="blue2"` geändert (entspricht dem bisherigen JS-Default in `theme/fluid/assets/js/fluid_theme.js`).
- **CSS-Klassen:** Bestehende Klassennamen bleiben abwärtskompatibel erhalten. Eine neue Utility-Klasse `.visually-hidden` wird ergänzt (und die Regeln für `.toggle-input` übernehmen dieses Muster direkt, ohne zwingende HTML-Änderung an bestehenden Toggle-Markups).
- **C++-APIs / CLI / Action-Inputs:** Keine Änderungen.

## Datenmodell

Keine Änderungen an `SiteContext`, `PageContext`, `localStorage`-Schlüsseln (`theme`, `mode`) oder Konfigurationsdateien.

## Umsetzung der Akzeptanzkriterien

| AC | Umsetzung | Test |
|---|---|---|
| AC-1 | `theme/fluid/assets/css/fluid.css`: `ul[class^="toc-level-"] a` nutzt `transition: color var(--transition-fast), opacity var(--transition-fast), transform var(--transition-fast);` (ohne doppeltes `ease`, ohne `all`). | `test_toc_link_transition_valid` |
| AC-2 | `theme/fluid/assets/css/fluid.css`: fehlerhaften `@starting-style`-Block (`font-display: swap`) und `img:empty::before` entfernen. | `test_no_invalid_starting_style_or_img_empty` |
| AC-3 | `theme/fluid/assets/css/fluid.css`: `:is(.gallery, .gallery-2) figure` und `:is(.gallery, .gallery-2) figure:hover`. | `test_gallery_selectors_target_figure` |
| AC-4 | `theme/fluid/assets/css/tokens.css`: `ui-monospace` ohne Anführungszeichen. `theme/fluid/assets/css/layouts.css`: `hr { border: 0; border-block-start: 1px solid var(--border); }`. | `test_ui_monospace_and_hr_border` |
| AC-5 | `theme/fluid/assets/css/fluid.css`: `ul[class^="toc-level-"]` (`list-style: none; padding-left: 0;`) vor `ul.toc-level-2` platzieren und `ul.toc-level-3, ul.toc-level-4` (bzw. `ul[class^="toc-level-"]` in `:where(...)`) mit höherer Spezifität; redundantes `border-left-width: 1px` im Matrix-Override entfernen. | `test_toc_cascade_and_matrix_border` |
| AC-6 | `theme/fluid/assets/css/layouts.css`: `border-bottom` nur auf `.site-header`; `.sidebar` unter `max-width: 899px` ohne blockierendes `overflow-y: hidden`/`white-space: nowrap` (in `fluid.css` sauber zurücksetzen oder in `layouts.css` entfernen). `fluid.css`: `.table` mit `border-collapse: separate; border-spacing: 0;`. | `test_footer_sidebar_mobile_and_table_collapse` |
| AC-7 | `theme/fluid/assets/css/tokens.css`: `@media (prefers-color-scheme: dark)`-Block mit `--mode-auto` entfernen; `:root[data-mode="light"] { color-scheme: light; }` und `:root[data-mode="dark"] { color-scheme: dark; }` setzen. `theme/desktop/fluid_template.html`: `<meta name="color-scheme" content="light dark">` und `data-theme="blue2"`. | `test_color_scheme_sync_and_template_meta` |
| AC-8 | `theme/fluid/assets/css/fluid.css`: alle 9 `color-mix(in oklch, ...)` auf `color-mix(in oklab, ...)` umstellen. | `test_color_mix_uses_oklab` |
| AC-9 | `theme/fluid/assets/css/fluid.css`: `.field-control`, `.select-control` und `.search-list a` auf `:focus-visible` mit `outline: 2px solid var(--color-primary); outline-offset: 2px;` umstellen (kein nacktes `outline: none`); `.tooltip:focus-within .tooltip-content` ergänzen. | `test_focus_visible_and_tooltip_keyboard` |
| AC-10 | `theme/fluid/assets/css/fluid.css`: `.visually-hidden` hinzufügen; `.toggle-input` mit `clip-path: inset(50%)` statt `display: none` verstecken und `.toggle-input:focus-visible + .toggle` ergänzen; `.btn-icon`/`.page-btn` auf `min-inline-size`/`min-block-size`; `.toggle` Höhe mindestens `1.5rem` sowie `@media (pointer: coarse)` mit mindestens `1.5rem` für `.input-checkbox`/`.input-radio`/`.toggle`. | `test_toggle_accessible_and_target_sizes` |
| AC-11 | `theme/fluid/assets/css/fluid.css`: dekorative `content`-Werte mit Fallback-Zeile und leerem Alt-Text (`content: "» "; content: "» " / "";`); `@view-transition`, `html { scroll-behavior: smooth; }`, `fadeInTab` und `translate`-Hover-Effekte in `@media (prefers-reduced-motion: no-preference)`; `.sidebar .nav-list li a:hover` mit `transform: translateX(0.35rem)` statt `padding-left`. | `test_generated_content_and_reduced_motion` |
| AC-12 | `tests/test_fluid_css.py`: prüft über alle 3 aktiven CSS-Dateien Klammer-/Kommentar-Balance sowie per Regex, dass kein Selektor ein Leerzeichen unmittelbar vor `:` (Nachfahren-Kombinator vor Pseudo-Selektor) enthält. | `test_css_balance_and_minifier_safety` |

## Sicherheit

- Keine Secrets, keine externen Abhängigkeiten, keine Änderungen an CI-Rechten oder Build-Tools.
- Durch den Wegfall von `img:empty::before` und die strikte Beschränkung auf statisches CSS/HTML entstehen keine neuen Angriffsflächen.
- Neue Python-Testdatei `tests/test_fluid_css.py` nutzt ausschließlich die Python-Standardbibliothek (`unittest`, `re`, `pathlib`) und trägt einen SPDX-Header (MIT).

## Offene Punkte

- Keine technischen Blocker für `fluid-css-fixes`.
- Ob `theme/desktop/fluid.html` und `theme/desktop/_fluid_template.html` künftig noch gepflegt oder entfernt werden, ist separat zu entscheiden.
- In `theme/fluid/assets/js/rz-*.js` eingebettete CSS-Kopien werden erst im Folge-Feature `rz-webcomponents-css-sync` aktualisiert.
