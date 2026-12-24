<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.2](#release-222)
- [PRD — CSS-Minifier: Leerzeichen vor Pseudo-Selektoren und in Strings erhalten (`minify-css-safety`)](#prd--css-minifier-leerzeichen-vor-pseudo-selektoren-und-in-strings-erhalten-minify-css-safety)
  - [Problem](#problem)
  - [Ziel](#ziel)
  - [Nutzer](#nutzer)
  - [Umfang](#umfang)
  - [Nicht-Ziele](#nicht-ziele)
  - [Akzeptanzkriterien](#akzeptanzkriterien)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: minify-css-safety
status: archived
archive-after:
touches:
  - include/plugins/css_minifier.hpp
  - src/plugins/minify_plugin.cpp
  - CMakeLists.txt
  - tests/**
release: 2.2.2
---

# PRD — CSS-Minifier: Leerzeichen vor Pseudo-Selektoren und in Strings erhalten (`minify-css-safety`)

## Problem

In `MinifyPlugin::minify_css` (`src/plugins/minify_plugin.cpp`) werden per Regex alle Leerzeichen um `{`, `}`, `:`, `;` und `,` entfernt (`\s*([{}:;,])\s*`) sowie Kommentare ohne Rücksicht auf String-Grenzen gestrichen:

- **Verfälschte CSS-Selektoren:** Ein Nachfahren-Kombinator direkt vor einem Pseudo-Selektor wird stillschweigend entfernt (z. B. `.parent :is(.a, .b)` → `.parent:is(.a,.b)`, `.card :focus-visible` → `.card:focus-visible`). Dadurch ändert sich die Semantik von „Nachfahre“ zu „Element selbst“.
- **Veränderte String-Literale und `url(...)`:** Da der Regex keine String-Grenzen (`"..."`, `'...'`) und kein unquotiertes `url(...)` kennt, werden Leerzeichen um `:`/`;`/`,` und Sequenzen wie `/* ... */` auch innerhalb von CSS-Strings (z. B. `content: "a : b, c;"`, `content: "/* ok */"`) sowie in `url(...)` verändert bzw. entfernt.

Das blockiert sicheres Refactoring (u. a. `fluid-css-tokens`) und kann bei beliebigen Nutzer-Themes still Bugs erzeugen.

## Ziel

`minify_css` erhält Leerzeichen vor `:` in Selektoren (soweit nicht Deklarations-Trennzeichen) sowie den unveränderten Inhalt von CSS-Strings (`"..."`, `'...'`, inkl. escaped Anführungszeichen) und unquotierten `url(...)`-Werten, während Whitespace- und Kommentar-Kompression außerhalb davon erhalten bleibt. Die Logik wird durch automatisierte C++-Unit-Tests (CTest) abgesichert.

## Nutzer

- Maintainer und Theme-Autoren von `gha_ghpages`.
- Nutzerinnen und Nutzer, die `gh_docs_bot` mit aktiviertem `minify`-Plugin betreiben.

## Umfang

- Zustandsbasierter CSS-Minifier `ssg::plugins::minify_css(std::string_view)` in `include/plugins/css_minifier.hpp` (header-only, C++23, keine externen Abhängigkeiten).
- Einbindung in `MinifyPlugin::minify_css` in `src/plugins/minify_plugin.cpp`.
- C++-Unit-Tests in `tests/test_minify_css.cpp` (eingebunden über `CTest` in `CMakeLists.txt`).
- Verifikation gegen reale Projekt-Stylesheets (`theme/fluid/assets/css/*.css`), Build in `$TMPDIR`, `ctest`, Python-Tests und `sdd`-Gates.

## Nicht-Ziele

- Änderungen an `minify_html` oder Einführung einer JS-Minifizierung.
- Einbinden externer CSS-Parser/Minifier-Bibliotheken (z. B. `lightningcss`, `esbuild`).
- Weitergehende CSS-Optimierungen (Farbverkürzung, Merging von Regeln, Shorthand-Kompression).
- Änderungen an `include/core/interfaces.hpp`, `action.yml` oder `theme/`.

## Akzeptanzkriterien

- **AC-1** Nachfahren-Kombinatoren vor Pseudo-Klassen/-Elementen bleiben erhalten (z. B. `.parent :is(.a, .b)`, `.card :focus-visible`, `.list :first-child`, `.box ::before` verlieren das Leerzeichen vor `:` nicht).
- **AC-2** Deklarations-Doppelpunkte innerhalb von Regelblöcken (`{ ... }`) werden weiterhin ohne umgebende Leerzeichen minifiziert (z. B. `color : red ;` → `color:red;`).
- **AC-3** Bei verschachteltem CSS (z. B. `.a { color: red; .b :hover { color: blue; } &:hover { ... } }` und `@media`) werden Selektor- und Deklarations-Doppelpunkte korrekt unterschieden; `:root`, `&:hover` und Pseudoelemente ohne vorangehendes Leerzeichen bleiben unverändert gültig.
- **AC-4** Inhalte in einfachen und doppelten Anführungszeichen (inkl. `\"`, `\'`, `content: "a : b, c;"`, `content: "/* keep */"`) sowie unquotierte `url(...)`-Werte bleiben inhaltlich unverändert (keine Kommentar- oder Whitespace-Entfernung darin).
- **AC-5** Bestehende Grundfunktion bleibt intakt: echte `/* ... */`-Kommentare werden entfernt, Zeilenumbrüche/Tabs/Mehrfach-Leerzeichen außerhalb von Strings zusammengefasst, und alle `calc(...)`-Ausdrücke sowie `theme/fluid/assets/css/*.css` bleiben nach Minifizierung syntaktisch gültig (inkl. `content: "» " / ""`).
