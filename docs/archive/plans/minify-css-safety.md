<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [feature: minify-css-safety
status: archived
archive-after:
release: 2.2.2](#feature-minify-css-safety%0Astatus-archived%0Aarchive-after%0Arelease-222)
- [Plan — CSS-Minifier: Leerzeichen vor Pseudo-Selektoren und in Strings erhalten (`minify-css-safety`)](#plan--css-minifier-leerzeichen-vor-pseudo-selektoren-und-in-strings-erhalten-minify-css-safety)
  - [Tasks](#tasks)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: minify-css-safety
status: archived
archive-after:
release: 2.2.2
---

# Plan — CSS-Minifier: Leerzeichen vor Pseudo-Selektoren und in Strings erhalten (`minify-css-safety`)

Reihenfolge der Umsetzung auf Branch `feature/minify-css-safety` (Issue #2). Jede Task nennt das Akzeptanzkriterium, auf das sie einzahlt.

## Tasks

- [x] AC-1 C++-Testdatei `tests/test_minify_css.cpp` (SPDX-MIT-Header, ohne externe Abhängigkeiten) mit `// minify-css-safety AC-1` bis `AC-5` anlegen und als CTest-Target `test_minify_css` in `CMakeLists.txt` registrieren.
- [x] AC-1 `include/plugins/css_minifier.hpp` (SPDX-MIT-Header) mit zustandsbasiertem `ssg::plugins::minify_css` implementieren (Nachfahren-Kombinatoren vor Pseudo-Selektoren erhalten).
- [x] AC-2 Deklarations-Doppelpunkte per Lookahead erkennen und umgebenden Whitespace entfernen.
- [x] AC-3 Verschachteltes CSS, `&:hover`, `:root`, `:is(...)` und `@media` korrekt unterscheiden.
- [x] AC-4 Strings (`"..."`, `'...'`, inkl. Escapes) und unquotierte `url(...)`-Werte unverändert erhalten.
- [x] AC-5 `src/plugins/minify_plugin.cpp` auf `ssg::plugins::minify_css` umstellen; Build in `$TMPDIR`, `ctest`, `python3 -m unittest discover -s tests`, `sdd lint` und `sdd gate pre-merge` ausführen.
