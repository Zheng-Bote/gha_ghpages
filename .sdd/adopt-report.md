<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [status: active](#status-active)
- [Adopt-Bericht — gha_ghpages](#adopt-bericht--gha_ghpages)
  - [Reifegrad: L0](#reifegrad-l0)
  - [Inventar](#inventar)
  - [Schritte](#schritte)
  - [Konflikte](#konflikte)
  - [Archivierung vor dem ersten Release](#archivierung-vor-dem-ersten-release)
  - [Hinweise](#hinweise)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
status: active
---

# Adopt-Bericht — gha_ghpages

Angewendet am 2026-12-18 auf Branch `sdd/adopt` (ausgehend von `main`), Profil `standard`.

## Reifegrad: L0

| Stufe | Kriterium | Erfüllt | Befund |
|---|---|---|---|
| L1 | Verfassung vorhanden | nein | constitution.md |
| L1 | Verfassung ohne Befunde (SDD-001, SDD-002a) | nein | 1 Befunde |
| L2 | PRD und Tech Spec getrennt vorhanden | nein | 0 PRD, 0 Tech Spec |
| L2 | Akzeptanzkriterien mit Kennung | nein | 0 AC-Kennungen, 0 Befunde SDD-021 |
| L3 | CI ruft sdd gate auf | nein | 5 Workflow-Datei(en) |
| L3 | Baseline vorhanden | nein | .sdd/baseline.json |
| L4 | Feature-Artefakte tragen feature: und status | ja | 0 von 0 ohne beide Felder |
| L4 | Archiv konfiguriert | ja | docs/archive |
| L4 | Archivierung aktuell (SDD-050) | ja | 0 Befunde |

**Nächster Schritt (L1):** Verfassung constitution.md anlegen (Schritt „Verfassung“ von sdd adopt --apply).

Der Reifegrad beschreibt den Stand vor der Übernahme.

## Inventar

- Artefaktpfade: Standardpfade von sdd init
- Verfassung: 0
- ADR: 0
- PRD: 0
- Tech Spec: 0
- Plan: 0
- Doku/Exploration: 23
- CI-Workflows: 5 (ruft `sdd gate` auf: nein)

| Datei | Typ | Grund |
|---|---|---|
| `.github/actions/doctoc/README.md` | Doku/Exploration | kein Muster |
| `README.md` | Doku/Exploration | kein Muster |
| `data/analyse.md` | Doku/Exploration | kein Muster |
| `docs/architecture/update_v2.md` | Doku/Exploration | kein Muster |
| `docs/development/Plugin_dev_guide.md` | Doku/Exploration | kein Muster |
| `docs/development/build.md` | Doku/Exploration | kein Muster |
| `docs/howtos/SSG_locally.md` | Doku/Exploration | kein Muster |
| `docs/howtos/User_Guide_v2.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/asciidoc.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/breadcrumb.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/emoji.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/html.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/info.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/markdown.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/mermaid.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/minify.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/office.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/overview.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/reading_time.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/search.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/shortcode.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/sitemap.md` | Doku/Exploration | kein Muster |
| `docs/themes/plugins/toc.md` | Doku/Exploration | kein Muster |

Die Zuordnung ist ein Vorschlag nach festen Mustern; „kein Muster“ heißt Doku/Exploration, nicht „geraten“.

## Schritte

1. **Konfiguration** — Commit `67f8a5f`: sdd.config.yaml
2. **Verfassung** — Commit `a317c73`: constitution.md
3. **Agenten-Dateien** — Commit `237fa49`: AGENTS.md, CLAUDE.md, GEMINI.md, .github/copilot-instructions.md
4. **Baseline** — Commit `aa434f5`: .sdd/baseline.json, .sdd/adr-lock.json
5. **Bericht** — diese Datei

Baseline: 0 Einträge.

## Konflikte

Keine.

## Archivierung vor dem ersten Release

Kein Feature-Artefakt ist abgeschlossen oder abgelaufen.

## Hinweise

- Ergänzte Feature-Artefakte tragen `status: active`. Längst umgesetzte Features im Release-Vorbereitungs-Commit nach dem Archiv verschieben — `sdd archive` setzt `status: archived`. `status: implemented` ist nur ein Erinnerungsstand und wird bis dahin als Befund gemeldet (SDD-050).
- Die Größenschwelle ist leer: SDD-020/030 verlangen erst dann PRD und Tech Spec, wenn `thresholds.layers` oder `touched_paths` gesetzt sind.
