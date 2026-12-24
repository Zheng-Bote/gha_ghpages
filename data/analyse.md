<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

- [CSS-Analyse: `theme/fluid/assets/css/`](#css-analyse-themefluidassetscss)
  - [Kurzfazit](#kurzfazit)
  - [1. Syntaxfehler & wirkungslose/fehlerhafte Regeln (Hohe Priorität)](#1-syntaxfehler--wirkungslosefehlerhafte-regeln-hohe-priorit%C3%A4t)
  - [2. Konsistenz & Wartbarkeit (Mittlere Priorität)](#2-konsistenz--wartbarkeit-mittlere-priorit%C3%A4t)
  - [3. Optimierungspotentiale (Accessibility, Farbe, Motion, Architektur)](#3-optimierungspotentiale-accessibility-farbe-motion-architektur)
  - [4. Projektkontext](#4-projektkontext)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

# CSS-Analyse: `theme/fluid/assets/css/`

- **Stand:** 2026-12-18
- **Geprüfte Dateien** (Ladereihenfolge laut [fluid_template.html](../theme/desktop/fluid_template.html#L10-L15)):
  1. [tokens.css](../theme/fluid/assets/css/tokens.css) (689 Zeilen)
  2. [layouts.css](../theme/fluid/assets/css/layouts.css) (164 Zeilen)
  3. [fluid.css](../theme/fluid/assets/css/fluid.css) (1572 Zeilen)
  4. `theme/fluid/assets/css/tokens copy.css` (404 Zeilen, nicht referenziert, inzwischen lokal gelöscht)

## Kurzfazit

Klammern, Kommentare und Semikolons sind in allen vier Dateien valide, und es wird kein `!important` verwendet. Ein automatischer `legacy-scan` lieferte 0 Treffer über 4 Dateien (prüft allerdings nur den deterministischen Teil von ca. 20 % des Regelkatalogs). In der manuellen Prüfung — abgeglichen mit den aktuellen Empfehlungen von **Modern Web Guidance** — zeigen sich mehrere konkrete CSS-Bugs, deutliche Redundanzen und Drift zwischen Tokens und Komponenten sowie Kontrast- und Barrierefreiheitslücken.

---

## 1. Syntaxfehler & wirkungslose/fehlerhafte Regeln (Hohe Priorität)

1. **Ungültige `transition`-Deklaration** — [fluid.css:910](../theme/fluid/assets/css/fluid.css#L910)
   `transition: all var(--transition-fast) ease;` expandiert mit `--transition-fast: 0.18s ease-out` zu `all 0.18s ease-out ease`. Zwei Timing-Functions sind ungültig — der Browser verwirft die gesamte Regel.
2. **Falsch platzierter `@font-face`-Descriptor & zweckloses `@starting-style`** — [fluid.css:15–22](../theme/fluid/assets/css/fluid.css#L15-L22)
   `font-display: swap;` ist nur innerhalb von `@font-face` gültig und wird auf `html` ignoriert. `body { background-color: var(--bg); }` in `@starting-style` ist identisch zum Zielwert und hat keinen Effekt.
3. **Fehlerhafter `.gallery`-Selektor** — [fluid.css:747–759](../theme/fluid/assets/css/fluid.css#L747-L759)
   `.gallery, .gallery-2 figure` und `.gallery, .gallery-2 figure:hover` treffen den gesamten `.gallery`-Container dauerhaft (auch ohne Hover). Gemeint ist `:is(.gallery, .gallery-2) figure` bzw. `:hover`.
4. **Wirkungslose `img:empty::before`-Regel** — [fluid.css:695–698](../theme/fluid/assets/css/fluid.css#L695-L698)
   `<img>` ist ein Replaced-Element; auf geladenen Bildern rendern Browser keine Pseudo-Elemente. Für kaputte Bilder gehört der Fallback-Text ins `alt`-Attribut, nicht in `content` (zudem hartkodiertes `color: red`).
5. **Generisches Font-Keyword in Anführungszeichen** — [tokens.css:483–484](../theme/fluid/assets/css/tokens.css#L483-L484)
   `"ui-monospace"` sucht nach einer lokal installierten Schriftart dieses Namens statt nach dem generischen Keyword `ui-monospace` (ohne Anführungszeichen).
6. **Subpixel-Rahmen auf `<hr>`** — [layouts.css:104–106](../theme/fluid/assets/css/layouts.css#L104-L106)
   `border: 0.01em solid var(--border);` ergibt bei `16px` nur `0.16px` (oft unsichtbar oder inkonsistent gerundet, außerdem 4-seitig). Besser: `border: 0; border-block-start: 1px solid var(--border);`.
7. **Unbeabsichtigte Kaskaden-Überschreibungen:**
   - **TOC-Padding gelöscht** — [fluid.css:859–898](../theme/fluid/assets/css/fluid.css#L859-L898): `ul[class^="toc-level-"]` (`padding-left: 0`, Spezifität `(0,1,1)`) überschreibt sowohl `ul.toc-level-2` (`padding-left: 1rem`, `(0,1,1)`, früher) als auch `.toc-level-3, .toc-level-4` (`padding-left: 0.8rem`, `(0,1,0)`).
   - **Matrix-TOC-Border** — [fluid.css:940–941](../theme/fluid/assets/css/fluid.css#L940-L941): `border-left-width: 1px;` wird direkt danach durch das Shorthand `border: 1px dashed ...;` überschrieben.
   - **Footer-Border** — [layouts.css:48–62](../theme/fluid/assets/css/layouts.css#L48-L62): `.site-footer` erbt `border-bottom` von `.site-header, .site-footer`, ohne es zurückzusetzen.
   - **Mobile-Sidebar-Konflikt** — [layouts.css:144–151](../theme/fluid/assets/css/layouts.css#L144-L151) vs. [fluid.css:1479–1484](../theme/fluid/assets/css/fluid.css#L1479-L1484): `fluid.css` macht `.sidebar` unter `900px` zur vertikalen Flex-Spalte, erbt aber `overflow-y: hidden; white-space: nowrap;` aus der horizontalen Scroll-Regel in `layouts.css` (kann lange Labels abschneiden).
   - **Tabellen-Ecken** — [fluid.css:1295–1299](../theme/fluid/assets/css/fluid.css#L1295-L1299): `border-collapse: collapse` verhindert meist `border-radius` + `overflow: hidden` auf `<table>` (besser `border-collapse: separate; border-spacing: 0;`).
8. **Totes `--mode-auto` & `color-scheme`-Desync** — [tokens.css:4–5](../theme/fluid/assets/css/tokens.css#L4-L5) & [tokens.css:95–99](../theme/fluid/assets/css/tokens.css#L95-L99)
   - `--mode-auto: dark;` wird nirgends verwendet. Ohne JS (oder vor `DOMContentLoaded` in [fluid_theme.js](../theme/fluid/assets/js/fluid_theme.js)) meldet `:root` zwar `color-scheme: light dark` (dunkle Scrollbars/Controls), rendert aber die hellen Seitenfarben.
   - Bei manuellem `data-mode="light"`/`"dark"` wird `color-scheme` nicht nachgezogen — native UI bleibt am OS-Modus kleben.
   - In [fluid_template.html:2](../theme/desktop/fluid_template.html#L2) fehlt `<meta name="color-scheme" content="light dark">` und es steht `data-theme="auto"`, das in `tokens.css` nicht existiert (fällt still auf `blue` zurück, bis JS auf `blue2` wechselt).
9. **Ungenutzte Dateikopie im Repo** — `theme/fluid/assets/css/tokens copy.css` war in Git getrackt, nirgends eingebunden und veraltet (ohne `blue2`, `matrix`, `tron`, `color-scheme`, `--bg-table-*`; inzwischen lokal gelöscht).

---

## 2. Konsistenz & Wartbarkeit (Mittlere Priorität)

- **Redundanz in [tokens.css](../theme/fluid/assets/css/tokens.css):** Das identische Light- und Dark-Mapping (`--bg` … `--bg-table-even`) wird für alle 10 Themes wiederholt. Ein einmaliges Mapping auf `:root` (z. B. mit `light-dark()`) eliminiert ca. 150 Zeilen. Zudem fehlt im `blue2`-Block ([tokens.css:471–480](../theme/fluid/assets/css/tokens.css#L471-L480)) `--shadow-soft: var(--shadow-soft-light);` als einzige Ausnahme (wirkt nur zufällig, weil `:root` selbst dieselbe Referenz trägt).
- **Fehlende Basis-Tokens:**
  - `--text-header` wird in [fluid.css:74](../theme/fluid/assets/css/fluid.css#L74) ohne Fallback verwendet, ist aber nur in `blue2` definiert.
  - `--code-*` ist nur in `blue2`, `matrix`, `tron` definiert (in `fluid.css` immerhin mit Fallbacks).
  - `--font-weight-normal` ([tokens.css:30](../theme/fluid/assets/css/tokens.css#L30)) ist ungenutzt, während [fluid.css:924](../theme/fluid/assets/css/fluid.css#L924) `font-weight: normal` hartkodiert.
- **Drift bei `.theme-preview-card`** — [fluid.css:442–519](../theme/fluid/assets/css/fluid.css#L442-L519) weicht bei 5 von 10 Themes von `tokens.css` ab:
  - `blue`: Primary-Hue `255` vs. `250`
  - `emerald`: Primary `oklch(0.72 0.14 150)` vs. `oklch(0.65 0.16 150)`
  - `amber`: Primary `0.82` vs. `0.78`, BG-Chroma `0.02` vs. `0.01`, Border `0.9` vs. `0.88`
  - `violet`: Hue `270` (und Primary `0.7 0.15`) vs. `290` (`0.6 0.2`) — während `--preview-border` bereits `290` nutzt
  - `blue2`: BG `oklch(0.985 0.002 260)` vs. `oklch(0.98 0.01 240)`
- **Inkonsistente Zustandsklassen:** Gemisch aus `.is-active` und `.active` (z. B. `.tab.active` neben `.tab-panel.is-active`). In der Sidebar existieren `.sidebar a.is-active` und `.sidebar .nav-list li a.active` nebeneinander; unter `900px` ([fluid.css:1509](../theme/fluid/assets/css/fluid.css#L1509)) wird nur `.is-active` gestylt.
- **Duplikate:**
  - `@media (min-width: 1024px) { body { max-width: 1600px; margin: auto; } }` steht identisch in [layouts.css:159–164](../theme/fluid/assets/css/layouts.css#L159-L164) und [fluid.css:1516–1521](../theme/fluid/assets/css/fluid.css#L1516-L1521).
  - `.field-control` und `.select-control` ([fluid.css:252–271](../theme/fluid/assets/css/fluid.css#L252-L271), [361–380](../theme/fluid/assets/css/fluid.css#L361-L380)) sind 1:1 kopiert.
  - `.gap-1..4` und `.grid-gap-1..4` ([fluid.css:997–1028](../theme/fluid/assets/css/fluid.css#L997-L1028)) sind redundant.
  - `.theme-preview-card` ist zweimal als Top-Level-Regel definiert ([fluid.css:429](../theme/fluid/assets/css/fluid.css#L429), [522](../theme/fluid/assets/css/fluid.css#L522)).
  - `.success-msg`, `.error-msg`, `.info-msg`, `.warning-msg` ([fluid.css:536–574](../theme/fluid/assets/css/fluid.css#L536-L574)) wiederholen alle Basisdeklarationen.
- **Gemischte Farbformate & Magic Values:** `tokens.css` mischt 166× `oklch()` mit 10× `rgba()` (Shadows & `--code-background`). `fluid.css` enthält hartkodierte Statusfarben, `oklch(0.99 0 0)`, Radien (`2px`, `4px`, `999px`) und Transitions (`0.18s ease-out`, `0.3s ease`, `0.35s ease`) statt der Tokens.
- **Stil & Fonts:** Nur [layouts.css:64–73](../theme/fluid/assets/css/layouts.css#L64-L73) nutzt natives CSS Nesting; der Rest ist flach. In `fluid.css` springt die Abschnittsnummerierung von `1)` direkt auf `3)`. Das `tron`-Theme ([tokens.css:607](../theme/fluid/assets/css/tokens.css#L607)) verlangt `"Orbitron", "Inter"`, die in `fluid_template.html` nicht geladen werden.

---

## 3. Optimierungspotentiale (Accessibility, Farbe, Motion, Architektur)

- **Farben & `color-mix()`:**
  - `fluid.css` nutzt 9× `color-mix(in oklch, ...)` mit `transparent` oder sehr niedrig gesättigten Hintergründen (`--bg`, `--bg-alt`, z. B. `slate`/`berry`). Auf `in oklab` umstellen, da `in oklch` bei geringer Sättigung (`C < 0.02`) durch einen Chromium-Bug einen rötlich-pinken Farbstich erzeugen kann.
  - **Kritische Kontraste (WCAG 1.4.3 fordert ≥ 4,5:1):** Hartkodiertes `oklch(0.99 0 0)` auf `--color-primary` / `--color-primary-soft` scheitert in den meisten Themes deutlich (z. B. `btn:hover` auf `blue` ~1,9:1, `btn-primary` auf `blue` ~3,1:1, `emerald` ~2,9:1, `amber` ~2,0:1, `tron` ~1,9:1, `slate` dark ~1,8:1, `matrix` ~1,3:1; einzelne OKLCH-Werte wie `matrix` `oklch(0.9 0.37 142)` liegen zudem außerhalb des sRGB-Gamuts). Auch `.info-msg`/`.badge` (`color: var(--color-primary-dark)`) sind im Dark Mode ohne Dark-Override kaum lesbar (`blue` ~2,6:1, `violet` ~2,0:1, `matrix` ~1,3:1), ebenso `.warning-msg` (~2,1:1) und `.success-msg` (~2,9:1) auf hellem Grund. Empfehlung: eigene Kontrast-Tokens (`--color-on-primary`, `--color-on-primary-soft`) sowie Dark-Varianten für Primär-/Statusfarben.
  - **Forced Colors Mode:** `@media (forced-colors: active)` fehlt komplett; `box-shadow`-Fokusringe und reine `background`-Checkmarks (`.input-checkbox:checked::after`) verschwinden im Windows High Contrast Mode.
- **Dark Mode vereinfachen:** Mit `light-dark()` lassen sich `--bg` … `--border` einmalig auf `:root` definieren; zusammen mit `:root[data-mode="dark"] { color-scheme: dark; }`, `:root[data-mode="light"] { color-scheme: light; }` und `<meta name="color-scheme" content="light dark">` funktioniert der Dark Mode auch ohne JS und synchronisiert native UI-Elemente.
- **Barrierefreiheit (Fokus, Toggle, Tooltip, Target-Größen):**
  - **`:focus` + `outline: none`** ([fluid.css:266–271](../theme/fluid/assets/css/fluid.css#L266-L271), [375–380](../theme/fluid/assets/css/fluid.css#L375-L380), [1548–1552](../theme/fluid/assets/css/fluid.css#L1548-L1552)) auf `:focus-visible` mit `outline` + `outline-offset` umstellen (`.search-list a:focus` hat derzeit gar keinen Fokus-Rahmen).
  - **Toggle nicht per Tastatur bedienbar:** `.toggle-input { display: none; }` ([fluid.css:347–349](../theme/fluid/assets/css/fluid.css#L347-L349)) entfernt das `<input>` aus Tab-Reihenfolge und Accessibility-Tree. Stattdessen eine `.visually-hidden`-Klasse (z. B. `clip-path: inset(50%)`) plus `.toggle-input:focus-visible + .toggle` nutzen.
  - **Tooltip:** [fluid.css:840–842](../theme/fluid/assets/css/fluid.css#L840-L842) reagiert nur auf `:hover` — `:focus-within` ergänzen.
  - **Klickziele & Text-Spacing:** `.input-checkbox`/`.input-radio` (`1rem`) und `.toggle` (`1.3rem` Höhe) liegen unter dem 24×24-px-Minimum (WCAG 2.5.8). Bei `.btn-icon`/`.page-btn` besser `min-inline-size`/`min-block-size` statt fester `width`/`height`.
  - **Dekorativer `content`:** `"» "` / `"> "` bei `.brief::before` und TOC-Links wird von Screenreadern vorgelesen — mit leerem Alt-Text (`content: "» " / "";`, davor `content: "» ";` als Fallback) stummschalten.
- **Motion & Performance:**
  - **`prefers-reduced-motion` fehlt überall.** `@view-transition`, `html { scroll-behavior: smooth; }`, `fadeInTab` und `translate`-Bewegungen sollten in `@media (prefers-reduced-motion: no-preference)` (bzw. unter `reduce` verkürzt) gekapselt werden.
  - `.sidebar .nav-list li a:hover` ([fluid.css:1415](../theme/fluid/assets/css/fluid.css#L1415)) ändert `padding-left` (Layout-Reflow) — besser `transform: translateX(...)`. Bei `.chip`/`.tab` (`transition: var(--transition-normal)` = `all`) konkrete Properties benennen.
- **Typografie, Layout & Architektur:**
  - `--font-size-root: clamp(16px, 1.2vw + 0.5rem, 22px)` ([tokens.css:26](../theme/fluid/assets/css/tokens.css#L26)) überschreibt mit `px`-Grenzen die Browser-Basisschriftgröße — besser `clamp(1rem, 1.2vw + 0.5rem, 1.375rem)`. Auf `body` fehlt eine einheitslose `line-height` (z. B. `1.5`), sowie `overflow-wrap: break-word` für lange URLs.
  - Auf `h1–h6` ([fluid.css:71](../theme/fluid/assets/css/fluid.css#L71)) passt `text-wrap: balance` besser als `text-wrap: pretty`.
  - Überlauf-Schutz: `minmax(min(250px, 100%), 1fr)` / `minmax(min(320px, 100%), 1fr)` bei Grids, `min-width: min(300px, 100%)` bei TOC/`blockquote` und ein scrollbarer Wrapper für `.table`.
  - `@layer reset, tokens, base, layout, components, utilities;` macht die Kaskade zwischen den drei Dateien explizit und vermeidet Spezifitätskonflikte.
  - In [layouts.css:33–37](../theme/fluid/assets/css/layouts.css#L33-L37) ist der Desktop-Override von `100dvh` zurück auf `100vh` unnötig (auf Desktop identisch).

---

## 4. Projektkontext

- **Eigener CSS-Minifier:** [minify_plugin.cpp:92](../src/plugins/minify_plugin.cpp#L92) entfernt per Regex alle Leerzeichen um `{ } : ; ,` (`\s*([{}:;,])\s*`). Aktuell bricht das keine der drei aktiven CSS-Dateien — sobald aber beim Refactoring ein Nachfahren-Kombinator direkt vor einem Pseudo-Selektor steht (z. B. `.parent :is(...)` oder `.parent :focus-visible`), wird er stillschweigend zu `.parent:focus-visible` zusammengezogen.
- **Eingebettete CSS-Kopien:** Mehrere gebundelte Web-Components in `theme/fluid/assets/js/rz-*.js` enthalten inlined Kopien von `tokens.css`/`fluid.css` (bzw. laden sie per `@import` in `rz-code-snippet.js` und `rz-github-card.js`). Nach CSS-Änderungen sollten diese Bundles entsprechend geprüft bzw. neu gebaut werden.
