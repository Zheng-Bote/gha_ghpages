<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.2](#release-222)
- [Tech Spec — Fluid CSS: Token-Konsolidierung, `light-dark()`, Kontraste und `@layer` (`fluid-css-tokens`)](#tech-spec--fluid-css-token-konsolidierung-light-dark-kontraste-und-layer-fluid-css-tokens)
  - [Architektur](#architektur)
    - [Cascade Layers (`AC-7`)](#cascade-layers-ac-7)
    - [Token-Modell mit `light-dark()` (`AC-1`, `AC-2`, `AC-3`)](#token-modell-mit-light-dark-ac-1-ac-2-ac-3)
    - [Anpassung bestehender Tests](#anpassung-bestehender-tests)
  - [Schnittstellen](#schnittstellen)
  - [Datenmodell](#datenmodell)
  - [Umsetzung der Akzeptanzkriterien](#umsetzung-der-akzeptanzkriterien)
  - [Sicherheit](#sicherheit)
  - [Offene Punkte](#offene-punkte)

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

# Tech Spec — Fluid CSS: Token-Konsolidierung, `light-dark()`, Kontraste und `@layer` (`fluid-css-tokens`)

Setzt das PRD `docs/prd/fluid-css-tokens.md` (Issue #7) um. Die Verfassung (`constitution.md`) hat Vorrang.

## Architektur

Betroffen ist ausschließlich **Themes & Frontend** (`theme/fluid/assets/css/tokens.css`, `layouts.css`, `fluid.css`) sowie `tests/`.

### Cascade Layers (`AC-7`)

Zu Beginn von `tokens.css` (als erstgeladenes Stylesheet, zur Sicherheit ebenfalls als Reihenfolge-Deklaration in `fluid.css` für Standalone-`@import`) wird die feste Schichtreihenfolge deklariert:

```css
@layer reset, tokens, base, layout, components, utilities;
```

- `tokens.css`: `@layer tokens { ... }`
- `layouts.css`: `@layer layout { ... }`
- `fluid.css`: `@layer reset` (`box-sizing`), `@layer base` (`@view-transition`, `html`, `body`, `h1–h6`, `figure`, `figcaption`, `blockquote`), `@layer components` (alle UI-Komponenten, TOC, Sidebar-Nav, Code, Search), `@layer utilities` (Flex, Grid, Spacing, Sizing, Display, `.visually-hidden`, Text, Container, Sections).

### Token-Modell mit `light-dark()` (`AC-1`, `AC-2`, `AC-3`)

Auf `:root` in `@layer tokens` werden alle semantischen Tokens einmalig definiert:
- `color-scheme: light dark;` (mit `:root[data-mode="light"] { color-scheme: light; }` und `:root[data-mode="dark"] { color-scheme: dark; }`).
- `--bg`, `--bg-alt`, `--bg-elevated`, `--text`, `--text-muted`, `--border`, `--shadow-color` jeweils per `light-dark(var(--color-*-light), var(--color-*-dark))`.
- `--shadow-soft: 0 10px 30px var(--shadow-color);` (in `matrix` und `tron` auf `0 0 12px var(--shadow-color)` angepasst; da `light-dark()` nur Farbwerte akzeptiert, bleibt die Geometrie im Shorthand).
- Basis-Defaults auf `:root`: `--text-header: var(--text);`, `--code-font-family`, `--code-text-shadow`, `--code-background`, `--code-color`, `--code-border`, `--code-border-radius`, `--code-box-shadow`.
- Status-Tokens mit `light-dark()`: `--color-success`, `--color-warning`, `--color-error` (Text/Border) plus passende Hintergründe über `color-mix(in oklab, ..., var(--bg))`.
- Kontrast-Tokens je Theme: `--color-on-primary`, `--color-on-primary-soft`, `--color-on-primary-dark` (`oklch(0.12 0 0)` oder `oklch(0.99 0 0)`, bei `slate`/`blue2`/`tron` per `light-dark()`), sowie `--color-accent-text: light-dark(var(--color-accent-text-light), var(--color-accent-text-dark))` für Text auf `--bg`/`--bg-alt` (`.info-msg`, `.badge`, `.chip.active`).
- Alle 10 Themes definieren nur noch ihre rohen Palette-, Primary-, Accent-Text- und Shadow-Color-Tokens (kein wiederholtes Mapping, keine `[data-theme="..."][data-mode="dark"]`-Blöcke).

### Anpassung bestehender Tests

In `tests/test_fluid_css.py` matched `test_footer_sidebar_mobile_and_table_collapse` bisher `@media (max-width: 899px)` bis `\n}` (Spalte 0). Durch `@layer layout { ... }` wird der Block eingerückt; der Regex wird auf eine einrückungsunabhängige, balancierte Block-Extraktion umgestellt (gleiche fachliche Prüfung).

## Schnittstellen

- Bestehende CSS-Klassennamen bleiben 100 % abwärtskompatibel (`.grid-gap-1..4` als Alias zu `.gap-1..4`; `.sidebar a:is(.is-active, .active)` auf Mobile).
- Neu: `.table-wrapper` (horizontales Scrollen für breite Tabellen).

## Datenmodell

Keine Änderungen.

## Umsetzung der Akzeptanzkriterien

| AC | Umsetzung | Test |
|---|---|---|
| AC-1 | `tokens.css`: `light-dark()`-Mapping auf `:root`, keine `[data-theme="..."][data-mode="dark"]`-Blöcke. | `test_light_dark_single_mapping` |
| AC-2 | `tokens.css` & `fluid.css`: Basis-Tokens auf `:root`, `--font-weight-normal` genutzt, 0× `rgba()`. | `test_base_tokens_and_no_rgba` |
| AC-3 | `tokens.css` & `fluid.css`: `--color-on-*`, `--color-accent-text`, Status-Tokens; alle 10 Themes ≥ 4,5:1 in Light & Dark. | `test_wcag_contrast_all_themes` |
| AC-4 | `fluid.css`: `@media (forced-colors: active)` für Fokus, Checkbox/Radio, Toggle. | `test_forced_colors_support` |
| AC-5 | `fluid.css`: ein `.theme-preview-card`-Block; alle 10 Themes exakt deckungsgleich mit `tokens.css`. | `test_preview_cards_match_tokens` |
| AC-6 | `fluid.css`: Duplikate zusammengeführt, Mobile-Sidebar unterstützt `.is-active` und `.active`. | `test_deduplication_and_mobile_active` |
| AC-7 | `tokens.css`, `layouts.css`, `fluid.css`: `@layer`-Deklaration und -Zuordnung; kein `100vh`-Override. | `test_cascade_layers_and_viewport` |
| AC-8 | `tokens.css` & `fluid.css`: `rem`-Root-Clamp, `body` `line-height` & `overflow-wrap`, `h1–h6` `text-wrap: balance`, `min(..., 100%)`, `.table-wrapper`. | `test_typography_and_overflow_guards` |
| AC-9 | `unittest`, `ctest` (`test_minify_css`), `sdd lint`, `sdd gate pre-merge`. | `test_no_unclosed_blocks_with_layers` |

## Sicherheit

- Keine neuen externen Abhängigkeiten, keine Secrets, keine C++-Änderungen.
- `tests/test_fluid_css_tokens.py` nutzt ausschließlich die Python-Standardbibliothek und trägt einen SPDX-MIT-Header.

## Offene Punkte

- `theme/fluid/assets/js/rz-*.js` Bundles werden separat in Issue #8 synchronisiert.
