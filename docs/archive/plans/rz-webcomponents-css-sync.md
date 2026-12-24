<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [feature: rz-webcomponents-css-sync
status: archived
archive-after:
release: 2.2.2](#feature-rz-webcomponents-css-sync%0Astatus-archived%0Aarchive-after%0Arelease-222)
- [Plan — Web-Components: eingebettetes CSS in `rz-*.js` bereinigen und Herkunft dokumentieren (`rz-webcomponents-css-sync`)](#plan--web-components-eingebettetes-css-in-rz-js-bereinigen-und-herkunft-dokumentieren-rz-webcomponents-css-sync)
  - [Tasks](#tasks)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: rz-webcomponents-css-sync
status: archived
archive-after:
release: 2.2.2
---

# Plan — Web-Components: eingebettetes CSS in `rz-*.js` bereinigen und Herkunft dokumentieren (`rz-webcomponents-css-sync`)

Reihenfolge der Umsetzung auf Branch `feature/rz-webcomponents-css-sync` (Issue #8).

## Tasks

- [x] AC-2 Die 6 Svelte-5-Bundles (`rz-clock.js`, `rz-datetime.js`, `rz-fontsize.js`, `rz-online.js`, `rz-weather.js`, `rz-environment.js`) vom toten `tokens.css`-Prefix, leeren At-Rules und den CSS-Altlasten aus #1/#7 bereinigen.
- [x] AC-3 Ungenutzte Arbeitskopien `rz-image-card copy.js` und `rz-image-card copy 2.js` entfernen.
- [x] AC-1 Herkunft (`rz_wc-lib`), fehlende Fluid-Quellen, Lizenzhinweis und Rebuild-Prozess in `docs/notes/web-components-origin.md` dokumentieren.
- [x] AC-2 Statische Tests inkl. `node --check` in `tests/test_rz_webcomponents.py` anlegen.
- [x] AC-2 `python3 -m unittest discover -s tests`, `sdd lint` und `sdd gate pre-merge` ausführen.
