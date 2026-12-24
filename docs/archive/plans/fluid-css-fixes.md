<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [feature: fluid-css-fixes
status: archived
archive-after:
release: 2.2.2](#feature-fluid-css-fixes%0Astatus-archived%0Aarchive-after%0Arelease-222)
- [Plan — Fluid CSS: Bugs, Kaskade und Barrierefreiheit beheben (`fluid-css-fixes`)](#plan--fluid-css-bugs-kaskade-und-barrierefreiheit-beheben-fluid-css-fixes)
  - [Tasks](#tasks)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: fluid-css-fixes
status: archived
archive-after:
release: 2.2.2
---

# Plan — Fluid CSS: Bugs, Kaskade und Barrierefreiheit beheben (`fluid-css-fixes`)

Reihenfolge der Umsetzung auf Branch `feature/fluid-css-fixes`. Jede Task nennt das Akzeptanzkriterium, auf das sie einzahlt. Basis ist [data/analyse.md](../../../data/analyse.md) und [docs/prd/fluid-css-fixes.md](../prd/fluid-css-fixes.md).

## Tasks

- [x] AC-12 Statische Testdatei `tests/test_fluid_css.py` (stdlib `unittest`) anlegen, die Klammer-/Kommentar-Balance, Minifier-Kompatibilität (kein Nachfahren-Leerzeichen vor `:`) sowie alle weiteren Kriterien (`fluid-css-fixes AC-1` bis `AC-12`) prüft. Vor den CSS-Änderungen einmal ausführen, damit die Tests rot sind.
- [x] AC-1 `transition` in `ul[class^="toc-level-"] a` (`theme/fluid/assets/css/fluid.css`) auf konkrete Properties mit `var(--transition-fast)` ohne doppeltes `ease` und ohne `all` korrigieren.
- [x] AC-2 Fehlerhaften `@starting-style`-Block (`font-display: swap`) und `img:empty::before` in `theme/fluid/assets/css/fluid.css` entfernen.
- [x] AC-3 Galerie-Selektoren in `theme/fluid/assets/css/fluid.css` auf `:is(.gallery, .gallery-2) figure` bzw. `:is(.gallery, .gallery-2) figure:hover` umstellen.
- [x] AC-4 In `theme/fluid/assets/css/tokens.css` Anführungszeichen um `ui-monospace` entfernen; in `theme/fluid/assets/css/layouts.css` `hr` auf `border: 0; border-block-start: 1px solid var(--border);` umstellen.
- [x] AC-5 TOC-Reset (`ul[class^="toc-level-"]`) vor `ul.toc-level-2` / `.toc-level-3` / `.toc-level-4` sortieren (bzw. Spezifität sauber angleichen) und redundantes `border-left-width: 1px` im Matrix-Override entfernen.
- [x] AC-6 In `theme/fluid/assets/css/layouts.css` `border-bottom` nur auf `.site-header` anwenden (oder auf `.site-footer` zurücksetzen); Mobile-Sidebar unter `@media (max-width: 899px)` von `overflow-y: hidden` und `white-space: nowrap` befreien; `.table` in `fluid.css` auf `border-collapse: separate; border-spacing: 0;` umstellen.
- [x] AC-7 `--mode-auto` in `theme/fluid/assets/css/tokens.css` entfernen und `:root[data-mode="light"] { color-scheme: light; }` sowie `:root[data-mode="dark"] { color-scheme: dark; }` ergänzen; in `theme/desktop/fluid_template.html` `<meta name="color-scheme" content="light dark">` einfügen und `data-theme="auto"` auf `data-theme="blue2"` ändern.
- [x] AC-8 Alle 9 `color-mix(in oklch, ...)`-Aufrufe in `theme/fluid/assets/css/fluid.css` auf `in oklab` umstellen.
- [x] AC-9 `.field-control`, `.select-control` und `.search-list a` auf `:focus-visible` mit `outline` und `outline-offset` umstellen; `.tooltip:focus-within .tooltip-content` ergänzen.
- [x] AC-10 `.visually-hidden`-Utility ergänzen und `.toggle-input` (inkl. `:focus-visible + .toggle`) darauf umstellen; `.btn-icon`/`.page-btn` auf `min-inline-size`/`min-block-size` umstellen und `.toggle` sowie `@media (pointer: coarse)`-Zielgrößen für `.input-checkbox`/`.input-radio`/`.toggle` auf mindestens `1.5rem` anheben.
- [x] AC-11 Dekoratives `::before`-`content` mit leerem Alt-Text und Fallback-Zeile versehen; `@view-transition`, `scroll-behavior: smooth`, `fadeInTab` und `translate`-Hover-Bewegungen in `@media (prefers-reduced-motion: no-preference)` kapseln; `.sidebar .nav-list li a:hover` von `padding-left` auf `transform: translateX(...)` umstellen.
- [x] AC-12 `python3 -m unittest discover -s tests`, `sdd lint` und `sdd gate pre-merge` ausführen und Ergebnis für den Pull Request dokumentieren.
