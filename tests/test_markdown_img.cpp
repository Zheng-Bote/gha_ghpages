/**
 * SPDX-FileComment: Unit Tests for Markdown Image Rendering (MD_SPAN_IMG)
 * SPDX-FileType: SOURCE
 * SPDX-FileContributor: ZHENG Robert
 * SPDX-FileCopyrightText: 2026 ZHENG Robert
 * SPDX-License-Identifier: MIT
 */

#include "plugins/markdown_plugin.hpp"

#include <cstdlib>
#include <iostream>
#include <string>
#include <string_view>

namespace {

#define TEST(suite, name) void suite##_##name()

int g_failures = 0;

class StubHost : public ssg::core::IPluginHost {
public:
  bool dispatch_md_enter(MD_BLOCKTYPE, void *, ssg::model::PageContext &,
                         std::ostream &) override {
    return false;
  }
  bool dispatch_md_leave(MD_BLOCKTYPE, void *, ssg::model::PageContext &,
                         std::ostream &) override {
    return false;
  }
  bool dispatch_md_text(MD_TEXTTYPE, const char *, MD_SIZE,
                        ssg::model::PageContext &, std::ostream &) override {
    return false;
  }
};

std::string render_md(std::string_view md) {
  StubHost host;
  ssg::plugins::MarkdownPlugin plugin(host);
  auto renderer = plugin.create_renderer(".md");
  ssg::model::PageContext ctx;
  ctx.raw_content = std::string(md);
  auto res = renderer->render(ctx);
  if (!res) {
    std::cerr << "[FAIL] render_md error: " << res.error() << "\n";
    ++g_failures;
    return "";
  }
  return *res;
}

void expect_eq(std::string_view label, std::string_view actual,
               std::string_view expected) {
  if (actual != expected) {
    std::cerr << "[FAIL] " << label << "\n  actual:   [" << actual
              << "]\n  expected: [" << expected << "]\n";
    ++g_failures;
  }
}

void expect_true(std::string_view label, bool cond) {
  if (!cond) {
    std::cerr << "[FAIL] " << label << "\n";
    ++g_failures;
  }
}

// markdown-img-support AC-1: Basic Markdown images (SVG, PNG, relative, https) render as <img>
TEST(MarkdownImg, RendersBasicImages) {
  expect_eq("AC-1 relative svg",
            render_md("![Systemkontext (D2)](00-system-context.svg)"),
            "<p><img src=\"00-system-context.svg\" alt=\"Systemkontext (D2)\"></p>\n");
  expect_eq("AC-1 nested svg",
            render_md("![C4](structurizr/SystemContext.svg)"),
            "<p><img src=\"structurizr/SystemContext.svg\" alt=\"C4\"></p>\n");
  expect_eq("AC-1 parent path png",
            render_md("![Logo](../diagrams/architecture.png)"),
            "<p><img src=\"../diagrams/architecture.png\" alt=\"Logo\"></p>\n");
  expect_eq("AC-1 https url",
            render_md("![Badge](https://example.com/badge.svg)"),
            "<p><img src=\"https://example.com/badge.svg\" alt=\"Badge\"></p>\n");
  expect_eq("AC-1 empty alt",
            render_md("![](icon.svg)"),
            "<p><img src=\"icon.svg\" alt=\"\"></p>\n");
}

// markdown-img-support AC-2: Optional title attribute is rendered only when present
TEST(MarkdownImg, RendersOptionalTitle) {
  expect_eq("AC-2 with title",
            render_md("![Arch](arch.svg \"System Architecture\")"),
            "<p><img src=\"arch.svg\" alt=\"Arch\" title=\"System Architecture\"></p>\n");
  const std::string without_title = render_md("![Arch](arch.svg)");
  expect_true("AC-2 no empty title attr",
              without_title.find("title=") == std::string::npos);
}

// markdown-img-support AC-3: Special characters are HTML-escaped and MD_ATTRIBUTE entities are preserved
TEST(MarkdownImg, EscapesAttributesAndPreservesEntities) {
  expect_eq("AC-3 escapes ampersand and quotes in alt/title",
            render_md("![A & \"B\" <C>](pic.svg?a=1&b=2 \"T & <U>\")"),
            "<p><img src=\"pic.svg?a=1&amp;b=2\" alt=\"A &amp; &quot;B&quot; &lt;C&gt;\" title=\"T &amp; &lt;U&gt;\"></p>\n");
  expect_eq("AC-3 entity preserved without double escaping",
            render_md("![R&amp;D](a.svg \"X&amp;Y\")"),
            "<p><img src=\"a.svg\" alt=\"R&amp;D\" title=\"X&amp;Y\"></p>\n");
}

// markdown-img-support AC-4: Nested inline formatting and nested images flatten to plain escaped alt text
TEST(MarkdownImg, FlattensNestedFormattingInAlt) {
  expect_eq("AC-4 em strong code in alt",
            render_md("![foo *bar* **baz** `qux`](x.svg)"),
            "<p><img src=\"x.svg\" alt=\"foo bar baz qux\"></p>\n");
  expect_eq("AC-4 nested image in alt",
            render_md("![outer ![inner](in.png)](out.svg)"),
            "<p><img src=\"out.svg\" alt=\"outer inner\"></p>\n");
  expect_eq("AC-4 raw html in alt is escaped",
            render_md("![a <b>bold</b>](x.svg)"),
            "<p><img src=\"x.svg\" alt=\"a &lt;b&gt;bold&lt;/b&gt;\"></p>\n");
}

// markdown-img-support AC-5: Unsafe URL schemes in src are rejected
TEST(MarkdownImg, RejectsUnsafeSchemes) {
  for (std::string_view bad : {
           "![x](javascript:alert(1))",
           "![x](JaVaScRiPt:alert(1))",
           "![x](vbscript:msgbox(1))",
           "![x](data:text/html,<script>alert(1)</script>)",
           "![x](&#106;avascript:alert(1))",
           "![x](&#x6a;avascript:alert(1))",
           "![x](java&colon;alert(1))",
           "![x](<  javascript:alert(1)>)",
       }) {
    const std::string out = render_md(bad);
    expect_true(std::string("AC-5 rejects ") + std::string(bad),
                out.find("<img") == std::string::npos &&
                    out.find("javascript") == std::string::npos &&
                    out.find("vbscript") == std::string::npos);
  }
  const std::string safe_data =
      render_md("![px](data:image/png;base64,iVBORw0KGgo=)");
  expect_true("AC-5 allows data:image/png",
              safe_data.find("<img src=\"data:image/png;base64,iVBORw0KGgo=\"") !=
                  std::string::npos);
}

// markdown-img-support AC-6: Linked image syntax [![alt](img)](href) works together with MD_SPAN_A
TEST(MarkdownImg, LinkedImageStillWorks) {
  expect_eq("AC-6 linked image",
            render_md("[![Build](badge.svg)](https://example.com)"),
            "<p><a href=\"https://example.com\"><img src=\"badge.svg\" alt=\"Build\"></a></p>\n");
}

} // namespace

int main() {
  MarkdownImg_RendersBasicImages();
  MarkdownImg_RendersOptionalTitle();
  MarkdownImg_EscapesAttributesAndPreservesEntities();
  MarkdownImg_FlattensNestedFormattingInAlt();
  MarkdownImg_RejectsUnsafeSchemes();
  MarkdownImg_LinkedImageStillWorks();

  if (g_failures != 0) {
    std::cerr << g_failures << " test failure(s).\n";
    return EXIT_FAILURE;
  }
  std::cout << "All markdown-img tests passed.\n";
  return EXIT_SUCCESS;
}
