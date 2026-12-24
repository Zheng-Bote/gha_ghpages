<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

- [ADR 0001 — Dynamische Release-Version in `action.yml`](#adr-0001--dynamische-release-version-in-actionyml)
  - [Kontext](#kontext)
  - [Entscheidung](#entscheidung)
  - [Konsequenzen](#konsequenzen)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
status: accepted
date: 2026-12-18
supersedes: []
references:
  - constitution.md
  - docs/prd/release-appimage-ci.md
---

# ADR 0001 — Dynamische Release-Version in `action.yml`

## Kontext

In `action.yml` waren bisher die Download-URLs für `SSG_gh_docs_bot-x86_64.AppImage` und `plugins.tar.gz` fest auf `v2.1.0` verdrahtet. Bei jedem neuen Release musste `action.yml` manuell angepasst werden.

Ein pauschales `releases/latest/download/...` würde jedoch zwei Risiken mit sich bringen:
1. Nutzer, die die Action bewusst auf einen Tag pinnen (`uses: Zheng-Bote/gha_ghpages@v2.3.0`), würden bei einem späteren Breaking Release (`v3.0.0`) still eine neuere Binary erhalten.
2. `constitution.md` (Security #4) verlangt, dass heruntergeladene Artefakte in `action.yml` auf feste Versionen, Tags oder Commit-SHAs gepinnt werden.

## Entscheidung

`action.yml` erhält ein optionales Input `version` (Default: `""`, abwärtskompatibel) und löst die Zielversion in drei Stufen auf (alle Werte werden über `env:` übergeben und gegen eine strikte Allowlist validiert):

1. **`inputs.version` gesetzt** (z. B. `v2.3.0` oder `latest`): verwendet explizit diese Version.
2. **`inputs.version` leer und `github.action_ref` ist ein SemVer-Tag (`vX.Y.Z...`)**: verwendet exakt `releases/download/${github.action_ref}/...`. Wer `@v2.3.0` pinnt, erhält garantiert das zugehörige Release `v2.3.0`.
3. **`inputs.version` leer und kein Tag** (z. B. `@main` oder lokales `./`): verwendet `releases/latest/download/...` — ausschließlich für Releases des eigenen Repositories `Zheng-Bote/gha_ghpages`.

Zusätzlich prüft `action.yml` die Integrität der geladenen Dateien per `sha256sum -c SHA256SUMS`, sobald das Release eine `SHA256SUMS`-Datei enthält (ältere Releases wie `v2.1.0` erzeugen eine GitHub-Actions-Warnung statt hart abzubrechen).

Präzisierung zu `constitution.md` (Security #4): Externe Abhängigkeiten und gepinnte Action-Aufrufe (`@vX.Y.Z`) bleiben strikt gepinnt. Der `latest`-Fallback gilt ausschließlich für eigene Releases von `Zheng-Bote/gha_ghpages`, wenn der Aufrufer selbst keinen Tag gepinnt hat (`@main` oder `./`).

## Konsequenzen

- **Positiv:** `action.yml` muss bei neuen Releases nicht mehr manuell geändert werden; gepinnte Nutzer (`@vX.Y.Z`) bleiben reproduzierbar und geschützt; Integrität neuer Releases wird per `SHA256SUMS` verifiziert.
- **Negativ / Risiko:** Aufrufer auf `@main` erhalten automatisch neue Major-Releases (gewolltes Rolling-Verhalten); `action.yml` darf beim Taggen erst funktionieren, sobald der Release-Workflow die Assets hochgeladen hat.
- **Verfassung:** Nach Freigabe dieses ADR (`status: accepted` durch den Menschen) kann `constitution.md` (Security #4) optional um den Verweis auf ADR 0001 ergänzt werden.
