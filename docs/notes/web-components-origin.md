<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

- [Herkunft & Build-Prozess der `rz-*.js` Web-Components](#herkunft--build-prozess-der-rz-js-web-components)
  - [Übersicht](#%C3%9Cbersicht)
  - [Quell-Repository & Lücke](#quell-repository--l%C3%BCcke)
  - [Durchgeführte Bereinigung (Issue #8)](#durchgef%C3%BChrte-bereinigung-issue-8)
  - [Künftiger Rebuild-Prozess](#k%C3%BCnftiger-rebuild-prozess)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

# Herkunft & Build-Prozess der `rz-*.js` Web-Components

- **Stand:** 2026-12-18 (Issue #8, `rz-webcomponents-css-sync`)
- **Zielordner:** `theme/fluid/assets/js/`

## Übersicht

Die Web-Components im Fluid-Theme stammen aus zwei Gruppen:

1. **Vanilla-Web-Components (laden CSS dynamisch):**
   - `rz-code-snippet.js`, `rz-github-card.js` — laden `../css/tokens.css` und `../css/fluid.css` per `@import url(...)` und sind daher automatisch aktuell.
   - `rz-image-card.js` — eigenständiges Custom Element (in `docs/themes/Web_Components.htm` verwendet).
2. **Kompilierte Svelte-5-Bundles (Shadow DOM, `custom-element.js` + `css.js`):**
   - `rz-clock.js`, `rz-datetime.js`, `rz-fontsize.js` (global in `theme/desktop/fluid_template.html` geladen), `rz-online.js`, `rz-weather.js`, `rz-environment.js`.
   - Weitere gebundelte Basis-Komponenten aus `rz_wc-lib` (z. B. `rz-breadcrumbs.js`, `rz-button-top.js`, `rz-cookie-alert.js`, `rz-footer.js`, `rz-gallery.js`, `rz-header.js`, `rz-imagecard.js`, `rz-imprint.js`, `rz-language.js`, `rz-loginform.js`, `rz-modal.js`, `rz-navmenu.js`, `rz-theme.js`).

## Quell-Repository & Lücke

- **Basis-Repository:** `Zheng-Bote/rz_wc-lib` (`git@github.com:Zheng-Bote/rz_wc-lib.git`, Stand `v0.2.0`, Commit `95de5bc`, Vite 6 + Svelte 5 + TypeScript).
- **Wichtige Abweichung (Stand 2026-12-18):**
  - `rz_wc-lib` enthält **nicht** die neueren Fluid-UI-Varianten der 6 oben genannten Svelte-Bundles: `rz-weather` und `rz-environment` fehlen dort vollständig; `rz-clock` ist dort noch eine ältere `.js`-Datei; `rz-online.svelte`, `rz-fontsize.svelte` und `rz-datetime.svelte` sind dort ältere Versionen ohne Fluid-Tokens/`:host`-Styling.
  - Ein einfaches `npm run build` in `rz_wc-lib` mit anschließendem Kopieren würde diese Komponenten daher **downgraden**.
  - **Lizenzhinweis:** In `rz_wc-lib` wurde `LICENSE` im Commit `95de5bc` auf **GNU LGPL v3** umgestellt, während `package.json` noch `"license": "MIT"` angibt. Vor einer erneuten Übernahme neuer Builds aus `rz_wc-lib` sollte die Lizenzvereinbarkeit mit `gha_ghpages` (MIT) geklärt werden.

## Durchgeführte Bereinigung (Issue #8)

Da die aktuellen Fluid-`.svelte`-Quellen nicht im Repository vorliegen, wurden die 6 kompilierten Svelte-5-Bundles direkt bereinigt (ohne Änderung an JS-Logik, `.svelte-<hash>`-Scoping oder komponenten-eigenem CSS):

- Der ~21,5 KB große tote `tokens.css`-Prefix (`:root { ... }`) wurde entfernt — `:root` greift innerhalb eines Shadow DOM nicht; CSS Custom Properties vererben bereits live vom Dokument-`:root` (`theme/fluid/assets/css/tokens.css`).
- Leere `@starting-style {}`- und `@media`-Blöcke sowie Kommentare aus dem eingebetteten `fluid.css`-Prefix wurden entfernt (~152 KB Gesamtersparnis über alle 6 Dateien; `rz-fontsize.js` von 31,9 KB auf 6,6 KB).
- Die in den Bundles verbliebenen gescopten `fluid.css`-Regeln wurden an die Fixes aus #1 und #7 angeglichen (`color-mix(in oklab, ...)`, `:focus-visible` mit `outline` + `outline-offset`, `border-collapse: separate; border-spacing: 0`, `text-wrap: balance`, `--color-on-primary`/`--color-on-primary-soft`/`--color-on-primary-dark`, `--color-accent-text`, barrierefreies `.toggle-input`, Entfernung der fehlerhaften `.gallery`-Container-Regeln, `minmax(min(..., 100%), 1fr)`).
- Ungenutzte Arbeitskopien `rz-image-card copy.js` und `rz-image-card copy 2.js` wurden entfernt. `rz-imagecard.js` (ohne Bindestrich, aus `rz_wc-lib`) ist aktuell nicht referenziert, wurde aber als Originaldatei belassen.

## Künftiger Rebuild-Prozess

Sobald die neueren Fluid-`.svelte`-Quellen in `rz_wc-lib` (oder einem dedizierten Quellen-Repo) eingepflegt sind:

1. In den `.svelte`-Komponenten **kein** komplettes `tokens.css` inline importieren (Tokens vererben automatisch durch Shadow DOM); benötigte `fluid.css`-Klassen gezielt importieren oder per `@import url("../css/fluid.css")` laden.
2. Im Quell-Repo bauen: `npm ci && npm run check && npm run build`.
3. Gebaute Dateien aus `dist/assets/` nach `theme/fluid/assets/js/` übernehmen.
4. `python3 -m unittest discover -s tests` ausführen (prüft u. a. `tests/test_rz_webcomponents.py`).
