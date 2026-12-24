<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [feature: fluid-css-tokens
status: archived
archive-after:
release: 2.2.2](#feature-fluid-css-tokens%0Astatus-archived%0Aarchive-after%0Arelease-222)
- [Plan — Fluid CSS: Token-Konsolidierung, `light-dark()`, Kontraste und `@layer` (`fluid-css-tokens`)](#plan--fluid-css-token-konsolidierung-light-dark-kontraste-und-layer-fluid-css-tokens)
  - [Tasks](#tasks)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: fluid-css-tokens
status: archived
archive-after:
release: 2.2.2
---

# Plan — Fluid CSS: Token-Konsolidierung, `light-dark()`, Kontraste und `@layer` (`fluid-css-tokens`)

Reihenfolge der Umsetzung auf Branch `feature/fluid-css-tokens` (Issue #7).

## Tasks

- [x] AC-1 Statische & Kontrast-Testdatei `tests/test_fluid_css_tokens.py` (SPDX-MIT-Header, `fluid-css-tokens AC-1` bis `AC-9`) anlegen und vorab rot ausführen.
- [x] AC-1 `theme/fluid/assets/css/tokens.css` auf `@layer tokens`, `light-dark()`-Mapping auf `:root` und Entfernung der 10 redundanten Mapping-/Dark-Blöcke umbauen.
- [x] AC-2 Fehlende Basis-Tokens (`--text-header`, `--code-*`, Status-Tokens) auf `:root` ergänzen, `rgba()` durch `oklch()` ersetzen, `--font-weight-normal` in `fluid.css` nutzen.
- [x] AC-3 Kontrast-Tokens (`--color-on-primary`, `--color-on-primary-soft`, `--color-on-primary-dark`, `--color-accent-text`) in `tokens.css` definieren und in `fluid.css` statt hartkodiertem `oklch(0.99 0 0)` / `--color-primary-dark` (als Text) einsetzen.
- [x] AC-4 `@media (forced-colors: active)` in `fluid.css` ergänzen (Fokus-Indikatoren, Checkbox/Radio, Toggle).
- [x] AC-5 `.theme-preview-card` in `fluid.css` zusammenführen und alle 10 Preview-Paletten exakt an `tokens.css` angleichen.
- [x] AC-6 Duplikate in `fluid.css` bereinigen (`@media (min-width: 1024px) body`, `.field-control`/`.select-control`, `.gap-1..4`/`.grid-gap-1..4`, Message-Box-Basis) und Mobile-Sidebar für `.is-active` + `.active` erweitern.
- [x] AC-7 `layouts.css` in `@layer layout` kapseln, unnötigen Desktop-`100vh`-Override entfernen; `fluid.css` in `@layer reset/base/components/utilities` kapseln; `tests/test_fluid_css.py` Block-Extraktion einrückungsunabhängig machen.
- [x] AC-8 Typografie (`--font-size-root` mit `rem`, `body` `line-height` & `overflow-wrap`, `h1–h6` `text-wrap: balance`), Overflow-Schutz (`min(..., 100%)`) und `.table-wrapper` ergänzen.
- [x] AC-9 `python3 -m unittest discover -s tests`, `ctest` (`test_minify_css`), `sdd lint` und `sdd gate pre-merge` ausführen.
