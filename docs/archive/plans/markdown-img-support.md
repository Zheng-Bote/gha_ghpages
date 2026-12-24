<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents**

  - [feature: markdown-img-support
status: archived
archive-after:
release: 2.2.3](#feature-markdown-img-support%0Astatus-archived%0Aarchive-after%0Arelease-223)
- [Plan — Markdown-Plugin: Bilder (`MD_SPAN_IMG`) als `<img>` rendern (`markdown-img-support`)](#plan--markdown-plugin-bilder-md_span_img-als-img-rendern-markdown-img-support)
  - [Tasks](#tasks)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

---
feature: markdown-img-support
status: archived
archive-after:
release: 2.2.3
---

# Plan — Markdown-Plugin: Bilder (`MD_SPAN_IMG`) als `<img>` rendern (`markdown-img-support`)

Reihenfolge der Umsetzung. Jede Task nennt das Akzeptanzkriterium, auf das sie einzahlt.

## Tasks

- [x] AC-1, AC-2, AC-3, AC-4, AC-5 `src/plugins/markdown_plugin.cpp` um `append_escaped_html()`, `append_md_attribute()`, `is_safe_image_src()`, `image_nesting_level`/`image_open` und `MD_SPAN_IMG`-Handling erweitern
- [x] AC-1, AC-2, AC-3, AC-4, AC-5, AC-6 Unit-Test `tests/test_markdown_img.cpp` schreiben und in `CMakeLists.txt` unter `BUILD_TESTING` registrieren
- [x] AC-6 `plugin_markdown` und `test_markdown_img` in `$TMPDIR` bauen und `ctest` ausführen (`include/rz_config.hpp` zurücksetzen), sowie `python3 -m unittest discover -s tests`, `sdd lint` und `sdd gate pre-merge` erfolgreich prüfen
