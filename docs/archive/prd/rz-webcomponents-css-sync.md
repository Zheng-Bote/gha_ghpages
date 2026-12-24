<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.2](#release-222)
- [PRD — Web-Components: eingebettetes CSS in `rz-*.js` bereinigen und Herkunft dokumentieren (`rz-webcomponents-css-sync`)](#prd--web-components-eingebettetes-css-in-rz-js-bereinigen-und-herkunft-dokumentieren-rz-webcomponents-css-sync)
  - [Problem](#problem)
  - [Ziel](#ziel)
  - [Nutzer](#nutzer)
  - [Umfang](#umfang)
  - [Nicht-Ziele](#nicht-ziele)
  - [Akzeptanzkriterien](#akzeptanzkriterien)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: rz-webcomponents-css-sync
status: archived
archive-after:
touches:
  - theme/fluid/assets/js/**
  - docs/**
  - tests/**
release: 2.2.2
---

# PRD — Web-Components: eingebettetes CSS in `rz-*.js` bereinigen und Herkunft dokumentieren (`rz-webcomponents-css-sync`)

## Problem

Sechs kompilierte Svelte-5-Web-Components in `theme/fluid/assets/js/` (`rz-clock.js`, `rz-datetime.js`, `rz-fontsize.js`, `rz-online.js`, `rz-weather.js`, `rz-environment.js`) enthielten veraltete, vollständig eingebettete Kopien von `tokens.css` und `fluid.css` (vor #1 und #7). Da die neueren Fluid-`.svelte`-Quellen in `Zheng-Bote/rz_wc-lib` (v0.2.0) fehlen, ist ein direkter Rebuild ohne Downgrade derzeit nicht möglich. Zudem lagen ungenutzte Arbeitskopien (`rz-image-card copy.js`, `rz-image-card copy 2.js`) im Verzeichnis.

## Ziel

Herkunft, Quellen-Lücke und künftiger Rebuild-Prozess der `rz-*.js`-Bundles sind nachvollziehbar dokumentiert. Die 6 aktiven Svelte-5-Bundles sind von totem `:root`-CSS und den bekannten CSS-Bugs aus #1/#7 bereinigt (ohne Downgrade der Komponenten), und die ungenutzten `copy`-Dateien sind entfernt.

## Nutzer

- Leserinnen und Leser (kleinere JS-Payloads, konsistentes Theming/Kontrast/Fokus-Verhalten auch innerhalb von Web-Components).
- Maintainer (klare Dokumentation von `rz_wc-lib`, fehlenden Quellen und Lizenzhinweis).

## Umfang

- Dokumentation in `docs/notes/web-components-origin.md`.
- Gezielte Bereinigung des eingebetteten CSS-Prefix in den 6 Svelte-5-Bundles (`rz-clock.js`, `rz-datetime.js`, `rz-fontsize.js`, `rz-online.js`, `rz-weather.js`, `rz-environment.js`).
- Entfernen von `theme/fluid/assets/js/rz-image-card copy.js` und `rz-image-card copy 2.js`.
- Statische Tests inkl. `node --check` in `tests/test_rz_webcomponents.py`.

## Nicht-Ziele

- Änderungen an `Zheng-Bote/rz_wc-lib` oder Rückportierung der Fluid-Komponenten in ein externes Repo.
- Änderungen an `theme/fluid/assets/css/`, C++-Code oder `CMakeLists.txt`.
- Entfernen von `rz-imagecard.js` (keine `copy`-Datei; nur dokumentiert).

## Akzeptanzkriterien

- **AC-1** Herkunft (`Zheng-Bote/rz_wc-lib`), Abweichungen (fehlende Fluid-Quellen, Lizenzhinweis LGPL-3.0 vs. MIT) und künftiger Build-Prozess der `rz-*.js`-Bundles sind in `docs/notes/web-components-origin.md` dokumentiert.
- **AC-2** Alle 6 Svelte-5-Bundles (`rz-clock.js`, `rz-datetime.js`, `rz-fontsize.js`, `rz-online.js`, `rz-weather.js`, `rz-environment.js`) enthalten weder den toten `tokens.css`-Prefix noch die bereinigten CSS-Altlasten (`color-mix(in oklch`, `outline:none`, `border-collapse:collapse`, `oklch(0.99 0 0)`, `"ui-monospace"`, `font-display:swap`, `img:empty`, fehlerhafte `.gallery`-Container-Regeln, `.toggle-input { display:none }`) und bestehen `node --check`.
- **AC-3** Die ungenutzten Arbeitskopien `rz-image-card copy.js` und `rz-image-card copy 2.js` sind aus `theme/fluid/assets/js/` entfernt.
