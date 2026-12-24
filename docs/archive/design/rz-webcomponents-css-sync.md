<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.2](#release-222)
- [Tech Spec — Web-Components: eingebettetes CSS in `rz-*.js` bereinigen und Herkunft dokumentieren (`rz-webcomponents-css-sync`)](#tech-spec--web-components-eingebettetes-css-in-rz-js-bereinigen-und-herkunft-dokumentieren-rz-webcomponents-css-sync)
  - [Architektur](#architektur)
  - [Schnittstellen](#schnittstellen)
  - [Datenmodell](#datenmodell)
  - [Umsetzung der Akzeptanzkriterien](#umsetzung-der-akzeptanzkriterien)
  - [Sicherheit](#sicherheit)
  - [Offene Punkte](#offene-punkte)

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

# Tech Spec — Web-Components: eingebettetes CSS in `rz-*.js` bereinigen und Herkunft dokumentieren (`rz-webcomponents-css-sync`)

Setzt das PRD `docs/prd/rz-webcomponents-css-sync.md` (Issue #8) um. Die Verfassung (`constitution.md`) hat Vorrang.

## Architektur

Betroffen ist ausschließlich **Themes & Frontend** (`theme/fluid/assets/js/`), Dokumentation (`docs/notes/web-components-origin.md`) und `tests/test_rz_webcomponents.py`.

Jedes der 6 Svelte-5-Bundles exportiert ein Custom Element mit Shadow DOM (`customElements.define(..., V(..., !0))`) und injiziert seinen `<style id="svelte-...">`-Block über `css.js` aus `const ...={hash:"svelte-...",code:`...`};`.

Da `:root` im Shadow DOM nicht auf `document.documentElement` matcht und CSS Custom Properties durch Shadow-DOM-Grenzen vererben, wird der eingebettete `tokens.css`-Prefix vollständig entfernt. Im eingebetteten `fluid.css`-Prefix bleiben nur die von Svelte gescopten Regeln erhalten, bereinigt um Kommentare, leere At-Rules und die in #1/#7 behobenen CSS-Defekte. Die eigentliche JS-Logik und das komponenten-eigene CSS (ab `:host` bzw. nach dem letzten `@media (min-width: 1024px) {}`) bleiben unverändert.

## Schnittstellen

Keine Änderungen an Custom-Element-Tag-Namen, Attributen, Events oder Dateinamen der aktiven Module.

## Datenmodell

Keine Änderungen.

## Umsetzung der Akzeptanzkriterien

| AC | Umsetzung | Test |
|---|---|---|
| AC-1 | `docs/notes/web-components-origin.md` dokumentiert `rz_wc-lib`, fehlende Fluid-Quellen, Lizenzhinweis und Rebuild-Prozess. | `test_origin_documentation_exists` |
| AC-2 | Bereinigung der `code:`-Template-Literals in allen 6 Svelte-5-Bundles (Ersparnis ~152 KB); Syntaxprüfung mit `node --check` und Klammer-Balance des eingebetteten CSS. | `test_bundles_cleaned_and_valid_js` |
| AC-3 | Löschen von `theme/fluid/assets/js/rz-image-card copy.js` und `rz-image-card copy 2.js`. | `test_unused_copy_files_removed` |

## Sicherheit

- Keine neuen externen Abhängigkeiten, keine Secrets, keine Änderungen an CI-Rechten.
- Der Lizenz-Unterschied in `rz_wc-lib` (`LGPL-3.0` vs. `MIT`) ist ausdrücklich als Hinweis dokumentiert (kein neuer Import aus `rz_wc-lib`).
- `tests/test_rz_webcomponents.py` trägt einen SPDX-MIT-Header.

## Offene Punkte

- Sobald die Fluid-`.svelte`-Quellen wieder im Quell-Repo vorliegen, sollten die 6 Bundles dort sauber neu gebaut werden (siehe `docs/notes/web-components-origin.md`).
