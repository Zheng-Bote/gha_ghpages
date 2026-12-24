<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [status: active](#status-active)
- [Verfassung — gha_ghpages](#verfassung--gha_ghpages)
  - [Architektur/Layering](#architekturlayering)
  - [Security](#security)
  - [Strikte Regeln](#strikte-regeln)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
status: active
---

# Verfassung — gha_ghpages

Diese Verfassung enthält die systemweiten, dauerhaften Regeln des Projekts `gh_docs_bot` (`gha_ghpages`). Feature-Inhalte (User Stories, Tasklisten, Planung) gehören in PRD, Tech Spec und Plan. Jede spätere Änderung einer Regel verweist auf ein ADR unter `docs/adr`.

## Architektur/Layering

1. Das Projekt ist in klare Schichten gegliedert:
   - **Datenmodell** (`include/model/`): enthält reine Kontext- und Zustandsstrukturen (`SiteContext`, `PageContext`) ohne Abhängigkeiten auf Core-Implementierungen oder Plugins.
   - **Kern & Schnittstellen** (`include/core/`, `src/core/`, `src/main.cpp`): stellt `IPlugin`, `IRenderer`, `IPluginHost`, `PluginManager`, `SiteBuilder` und den CLI-Einstieg bereit. Der Kern hängt ausschließlich vom Datenmodell und den eingebundenen Basis-Bibliotheken ab, nicht von konkreten Plugin-Implementierungen.
   - **Plugins** (`include/plugins/`, `src/plugins/`): werden als eigenständige Shared Libraries gebaut, implementieren `ssg::core::IPlugin` (optional `IRenderer`) und exportieren ausschließlich die C-Fabrikfunktionen `create_plugin` und `destroy_plugin`. Plugins greifen nicht direkt auf interne Implementierungsdetails anderer Plugins zu.
   - **Build-Konfiguration** (`configure/`, `CMakeLists.txt`): erzeugt `rz_config.hpp` und verwaltet C++-Targets und Abhängigkeiten zentral.
   - **Themes & Frontend** (`theme/`): enthält Inja-Templates, Konfigurationsdateien sowie statische Assets (CSS, JS, Icons). Themes sind vom C++-Kern entkoppelt und kommunizieren nur über Template-Variablen, DOM-Struktur und Design-Tokens.
   - **Packaging & Automation** (`action.yml`, `create_appimage.sh`, `.github/workflows/`): kapselt die Ausführung als Composite GitHub Action, AppImage-Erzeugung und CI-Prüfungen ohne eigene SSG-Fachlogik.
2. Nicht abwärtskompatible Änderungen an den öffentlichen Plugin-Schnittstellen in `include/core/interfaces.hpp` oder an den Inputs von `action.yml` erfordern ein ADR.
3. Der C++-Standard ist C++23 (`CMAKE_CXX_STANDARD 23`) mit CMake ab Version 3.23.

## Security

1. **Keine Secrets im Repository:** Zugangsdaten, Tokens, private Schlüssel und produktive personenbezogene Daten dürfen weder im Code noch in Konfigurationen, Tests, Themes oder Dokumenten abgelegt werden.
2. **Sichere Ein- und Ausgabe:** Dokumentationsdateien, Pfade aus Konfigurationen/CLI-Argumenten sowie externe Tool-Aufrufe (z. B. `asciidoctor`, Archiv-Entpacken für ODT/DOCX) sind als nicht vertrauenswürdige Eingaben zu behandeln; Pfad-Traversal (`..`) und Shell-Injection bei externen Kommandos sind zu verhindern.
3. **Minimale Rechte in CI:** GitHub-Actions-Workflows erhalten nur die minimal nötigen `permissions` (Least Privilege).
4. **Abhängigkeiten & Lieferkette:** Neue oder aktualisierte externe C++-Abhängigkeiten (inkl. `FetchContent`), GitHub Actions und heruntergeladene Artefakte in `action.yml` werden auf feste Versionen, Tags oder Commit-SHAs gepinnt und über die CI-Workflows (`quality_security.yml`, `sbom.yml`) geprüft bzw. per SBOM erfasst.
5. **Lizenz- und Sicherheitskonformität:** Neue Quelldateien tragen einen gültigen SPDX-Header passend zur MIT-Lizenz des Projekts (REUSE-kompatibel). Bestehende statische Analysen (CodeQL, Cppcheck) dürfen nicht stillschweigend abgeschaltet werden; Ausnahmen sind zu begründen.

## Strikte Regeln

1. **Präzedenz der Artefakte:** Bei Widersprüchen gilt `constitution.md` vor ADR (`docs/adr`), vor Tech Spec (`docs/design`), vor PRD (`docs/prd`), vor Plan (`docs/plans`).
2. **Kein direkter Commit auf `main`:** Änderungen erfolgen nach Abschluss der SDD-Übernahme über ein Issue, einen eigenen Feature-Branch und einen Pull Request. Das Mergen, die Baseline (`sdd baseline`), das ADR-Lockfile und die Freigabe von ADRs entscheidet ausschließlich der Mensch.
3. **Pflichtprüfungen vor Merge:** Vor jedem Merge müssen `sdd lint` und `sdd gate pre-merge` sowie die relevanten CI-Prüfungen (`quality_security.yml`) erfolgreich durchlaufen.
4. **Sauberes Repository:** Temporäre Backups, Arbeitskopien, generierte Build-Artefakte und IDE-Dateien werden nicht neu eingecheckt.
5. **Tests & Nachvollziehbarkeit:** Neue oder geänderte Anforderungen aus einem PRD werden durch passende Tests oder dokumentierte Prüfungen belegt; jeder Test referenziert seine Kriteriums-Kennung gemäß `AGENTS.md` direkt über der Definition.
