<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.2](#release-222)
- [PRD — Fluid CSS: Token-Konsolidierung, `light-dark()`, Kontraste und `@layer` (`fluid-css-tokens`)](#prd--fluid-css-token-konsolidierung-light-dark-kontraste-und-layer-fluid-css-tokens)
  - [Problem](#problem)
  - [Ziel](#ziel)
  - [Nutzer](#nutzer)
  - [Umfang](#umfang)
  - [Nicht-Ziele](#nicht-ziele)
  - [Akzeptanzkriterien](#akzeptanzkriterien)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: fluid-css-tokens
status: archived
archive-after:
touches:
  - theme/fluid/assets/css/**
  - tests/**
release: 2.2.2
---

# PRD — Fluid CSS: Token-Konsolidierung, `light-dark()`, Kontraste und `@layer` (`fluid-css-tokens`)

## Problem

Nach Behebung der kritischen Bugs in #1 (`fluid-css-fixes`) bestehen in `theme/fluid/assets/css/` noch folgende Konsistenz-, Wartbarkeits- und Zugänglichkeitslücken (siehe [data/analyse.md](../../../data/analyse.md)):

- `tokens.css` wiederholt das Light- und Dark-Mapping (`--bg` … `--bg-table-even`) für alle 10 Themes; `--text-header`, `--code-*` und Status-Tokens fehlen auf `:root`; `--font-weight-normal` ist ungenutzt; 10 `rgba()`-Werte mischen sich mit `oklch()`; ohne JS fällt `:root` bei `prefers-color-scheme: dark` weiter auf helle Farben zurück.
- Kontraste auf `--color-primary`, `--color-primary-soft`, `--color-primary-dark` (im Dark Mode) sowie Status-Meldungen liegen teils deutlich unter WCAG 1.4.3 (4,5:1), weil `oklch(0.99 0 0)` hartkodiert ist.
- `@media (forced-colors: active)` fehlt (Fokus-Schatten, Checkbox-/Radio-Haken und Toggle-Knobs verschwinden im Windows High Contrast Mode).
- `.theme-preview-card` weicht bei 5 von 10 Themes von `tokens.css` ab und ist zweimal als Top-Level-Selektor definiert.
- Duplikate: `@media (min-width: 1024px) body` (in `layouts.css` und `fluid.css`), `.field-control`/`.select-control`, `.gap-1..4`/`.grid-gap-1..4`, `.success-msg`/`.error-msg`/`.info-msg`/`.warning-msg`; Mobile-Sidebar stylt nur `.is-active`, nicht `.active`.
- Keine expliziten `@layer`; unnötiger Desktop-Override `100dvh` → `100vh`; `--font-size-root` nutzt `px`-Grenzen; `body` hat keine `line-height`; `h1–h6` nutzen `text-wrap: pretty` statt `balance`; Grids, TOC, `blockquote` und Tabellen fehlen Overflow-Schutz bzw. `.table-wrapper`.

## Ziel

Schlanke, konsistente, kontrastkonforme CSS-Architektur im Fluid-Theme auf Basis von **Baseline Widely Available** (`light-dark()`, `@layer`, `oklch()`) bei voller Abwärtskompatibilität bestehender Klassennamen.

## Nutzer

- Leserinnen und Leser der mit `gh_docs_bot` erzeugten Dokumentationsseiten (inkl. Dark Mode ohne JS, Sehbehinderung/Kontrastbedarf, Forced Colors Mode und schmaler Viewports).
- Maintainer und Theme-Autoren von `gha_ghpages`.

## Umfang

- Umbau von `theme/fluid/assets/css/tokens.css`, `layouts.css` und `fluid.css` gemäß den Akzeptanzkriterien.
- Automatisierte statische und WCAG-Kontrast-Prüfungen in `tests/test_fluid_css_tokens.py` (inkl. Abgleich gegen bestehenden `tests/test_fluid_css.py`).

## Nicht-Ziele

- Änderungen an HTML-Klassen in bestehenden `docs/`-Seiten oder an `theme/fluid/assets/js/rz-*.js` (separates Issue #8).
- Nachladen externer Webfonts (`Orbitron`/`Inter` für `tron`).
- Änderungen an C++-Code, `CMakeLists.txt` oder `action.yml`.

## Akzeptanzkriterien

- **AC-1** `tokens.css` nutzt `light-dark()` für das einmalige semantische Mapping (`--bg`, `--bg-alt`, `--bg-elevated`, `--text`, `--text-muted`, `--border`, `--shadow-color`) auf `:root` (funktioniert auch ohne JS nach OS-Präferenz) und entfernt die redundanten Light-/Dark-Mapping-Blöcke der 10 Themes.
- **AC-2** Fehlende Basis-Tokens (`--text-header`, `--code-*`, Status-Tokens) sind auf `:root` definiert; `--font-weight-normal` wird in `fluid.css` genutzt; `tokens.css` enthält keine `rgba()`-Werte mehr (durchgängig `oklch()`).
- **AC-3** Kontrast-Tokens (`--color-on-primary`, `--color-on-primary-soft`, `--color-on-primary-dark`, `--color-accent-text`) sowie Light-/Dark-Statusfarben stellen sicher, dass alle 10 Themes für Buttons, Badges/Info-Meldungen/Chips und Status-Boxen im Light- und Dark-Mode mindestens 4,5:1 (WCAG 1.4.3) erreichen (automatisch geprüft im Test).
- **AC-4** `@media (forced-colors: active)` sichert Fokus-Indikatoren, Checkbox-/Radio-Haken und Toggle-Knobs mit Systemfarben ab.
- **AC-5** `.theme-preview-card` ist zu einem Basis-Selektor zusammengeführt und alle 10 Preview-Karten stimmen farblich exakt mit den Light-Werten in `tokens.css` überein (kein Drift).
- **AC-6** Duplikate sind bereinigt: doppeltes `@media (min-width: 1024px) body` aus `fluid.css` entfernt; `.field-control`/`.select-control`, `.gap-1..4`/`.grid-gap-1..4` (abwärtskompatibel) und gemeinsame Basis von `.success-msg`/`.error-msg`/`.info-msg`/`.warning-msg` zusammengeführt; Mobile-Sidebar unterstützt sowohl `.is-active` als auch `.active`.
- **AC-7** Explizite Cascade Layers (`@layer reset, tokens, base, layout, components, utilities;`) sind eingeführt; der unnötige Desktop-Override `100dvh` → `100vh` in `layouts.css` ist entfernt.
- **AC-8** Typografie & Overflow: `--font-size-root` nutzt `rem`-Grenzen (`clamp(1rem, 1.2vw + 0.5rem, 1.375rem)`), `body` hat eine einheitslose `line-height` und `overflow-wrap: break-word`, `h1–h6` nutzen `text-wrap: balance`, Grids/TOC/`blockquote` nutzen `min(..., 100%)` und `.table-wrapper` ermöglicht horizontales Scrollen.
- **AC-9** Alle Tests (`python3 -m unittest discover -s tests` und `ctest` mit `test_minify_css`), `sdd lint` und `sdd gate pre-merge` sind grün (0 error, 0 warn).
