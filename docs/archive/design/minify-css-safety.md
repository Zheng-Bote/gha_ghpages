<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [release: 2.2.2](#release-222)
- [Tech Spec — CSS-Minifier: Leerzeichen vor Pseudo-Selektoren und in Strings erhalten (`minify-css-safety`)](#tech-spec--css-minifier-leerzeichen-vor-pseudo-selektoren-und-in-strings-erhalten-minify-css-safety)
  - [Architektur](#architektur)
    - [Algorithmus (zustandsbasierter Scanner)](#algorithmus-zustandsbasierter-scanner)
  - [Schnittstellen](#schnittstellen)
  - [Datenmodell](#datenmodell)
  - [Umsetzung der Akzeptanzkriterien](#umsetzung-der-akzeptanzkriterien)
  - [Sicherheit](#sicherheit)
  - [Offene Punkte](#offene-punkte)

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

# Tech Spec — CSS-Minifier: Leerzeichen vor Pseudo-Selektoren und in Strings erhalten (`minify-css-safety`)

Setzt das PRD `docs/prd/minify-css-safety.md` um. Die Verfassung (`constitution.md`) hat Vorrang; diese Tech Spec darf sie präzisieren, nie lockern.

## Architektur

Betroffen ist die Plugin-Schicht (`include/plugins/css_minifier.hpp`, `src/plugins/minify_plugin.cpp`), die Build-Konfiguration (`CMakeLists.txt` für ein kleines CTest-Target) sowie `tests/test_minify_css.cpp`.

Die reine Minifizierungslogik wird als inline-Funktion `ssg::plugins::minify_css(std::string_view input) -> std::string` in `include/plugins/css_minifier.hpp` ausgelagert. `MinifyPlugin::minify_css` in `src/plugins/minify_plugin.cpp` delegiert direkt dorthin. So lässt sich die Funktion ohne `dlopen` und ohne Abhängigkeiten auf `IPlugin` direkt per Unit-Test prüfen.

### Algorithmus (zustandsbasierter Scanner)

1. **Strings (`"..."`, `'...'`):** Zeichenweise unverändert kopieren inkl. Backslash-Escapes (`\\`, `\"`, `\'`).
2. **Kommentare (`/* ... */`):** Außerhalb von Strings und `url(...)` vollständig überspringen, ohne künstliches Leerzeichen zu erzeugen (bestehendes `pending_space` bleibt erhalten).
3. **`url(...)`:** Case-insensitiv außerhalb von Strings/Kommentaren erkannt. Nach `url(` optionales führendes Whitespace überspringen; folgt `"` oder `'`, wird der String unverändert kopiert, sonst der unquotierte Inhalt bis zur schließenden `)` (mit Trimmen von optionalem trailing Whitespace vor `)`).
4. **Whitespace:** Läufe aus Leerzeichen, `\t`, `\r`, `\n`, `\f` werden auf ein einzelnes Flag `pending_space` reduziert.
5. **Trennzeichen `{`, `}`, `;`, `,`:** Verwerfen `pending_space` davor und setzen `skip_following_ws = true` (bei `{`, `}`, `;` auf `paren_depth == 0` wird zudem `in_decl_value = false` zurückgesetzt).
6. **Doppelpunkt `:`:**
   - Ein Lookahead `is_declaration_colon(input, pos)` überspringt Strings, Kommentare sowie balancierte `(...)` und `[...]`: trifft es zuerst auf `;` oder `}` (bei Klammer-Tiefe 0), handelt es sich um einen **Deklarations-Doppelpunkt** (Leerzeichen davor und danach entfernen, `in_decl_value = true`).
   - Trifft es zuerst auf `{` (oder `)` / Eingabeende), handelt es sich um einen **Selektor-Doppelpunkt** (bzw. einen `:` innerhalb von `(...)`, z. B. `:is(.a, .b :hover)`): ein eventuell vorhandenes `pending_space` bleibt erhalten, sofern das vorherige ausgegebene Zeichen nicht leer und kein Trennzeichen aus `{`, `}`, `;`, `,`, `(`, `:` ist. Nach `:` wird `skip_following_ws = true` gesetzt.
   - Innerhalb eines bereits laufenden Deklarationswerts (`in_decl_value == true`) werden nachfolgende `:` (z. B. in Custom Properties) ohne Entfernen eines vorangehenden Leerzeichens übernommen.
7. **Sonstige Zeichen:** Bei `pending_space` wird genau ein `' '` ausgegeben (außer nach `{`, `}`, `;`, `,`, `(`, `:` oder am Anfang), anschließend das Zeichen selbst.

## Schnittstellen

- Neu (intern in `ssg::plugins`): `std::string minify_css(std::string_view input)` in `include/plugins/css_minifier.hpp`.
- `MinifyPlugin` (`create_plugin` / `destroy_plugin`, `IPlugin`) bleibt unverändert.
- `CMakeLists.txt`: `include(CTest)` und bei `BUILD_TESTING` ein leichtgewichtiges Target `test_minify_css` (keine externen Test-Frameworks).

## Datenmodell

Keine Änderungen.

## Umsetzung der Akzeptanzkriterien

| AC | Umsetzung | Test |
|---|---|---|
| AC-1 | Scanner behält `pending_space` vor Selektor-`:` bei Nachfahren-Kombinator. | `TEST(MinifyCss, DescendantPseudoSelectors)` |
| AC-2 | Lookahead erkennt Deklarations-`:` und entfernt umgebenden Whitespace. | `TEST(MinifyCss, DeclarationColonsMinified)` |
| AC-3 | Lookahead + `paren_depth` unterscheiden Selektor- und Deklarations-`:` auch bei verschachteltem CSS und `@media`. | `TEST(MinifyCss, NestedCssAndAtRules)` |
| AC-4 | Verbatim-Kopie für `"..."`, `'...'` (inkl. Escapes) und unquotierte `url(...)`. | `TEST(MinifyCss, StringsAndUrlsPreserved)` |
| AC-5 | Kommentar-/Whitespace-Entfernung, `calc(...)` und Lauf über echte `theme/fluid/assets/css/*.css` inkl. `content: "» " / ""` und Klammer-Balance. | `TEST(MinifyCss, CommentsCalcAndRealFluidCss)` |

## Sicherheit

- Kein `std::regex` mehr in `minify_css` (eliminiert potentielles katastrophales Backtracking bei böswilligen/sehr langen Eingaben).
- Keine Pufferüberläufe (reine `std::string` / `std::string_view`-Indexprüfungen), keine neuen externen Abhängigkeiten.
- Neue Dateien tragen SPDX-MIT-Header gemäß `constitution.md` (Security #5).

## Offene Punkte

- `minify_html` bleibt unverändert (Nicht-Ziel).
