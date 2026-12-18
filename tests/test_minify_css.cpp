/**
 * SPDX-FileComment: Unit Tests for CSS Minifier
 * SPDX-FileType: SOURCE
 * SPDX-FileCopyrightText: 2026 ZHENG Robert
 * SPDX-License-Identifier: MIT
 */

#include "plugins/css_minifier.hpp"

#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <string>
#include <string_view>

namespace {

#define TEST(suite, name) void suite##_##name()

int g_failures = 0;

void expect_eq(std::string_view label, std::string_view actual,
               std::string_view expected) {
  if (actual != expected) {
    std::cerr << "[FAIL] " << label << "\n  actual:   " << actual
              << "\n  expected: " << expected << "\n";
    ++g_failures;
  }
}

void expect_true(std::string_view label, bool cond) {
  if (!cond) {
    std::cerr << "[FAIL] " << label << "\n";
    ++g_failures;
  }
}

bool braces_balanced(std::string_view css) {
  int depth = 0;
  char in_str = '\0';
  for (std::size_t i = 0; i < css.size(); ++i) {
    const char c = css[i];
    if (in_str != '\0') {
      if (c == '\\' && i + 1 < css.size()) {
        ++i;
        continue;
      }
      if (c == in_str) {
        in_str = '\0';
      }
    } else if (c == '"' || c == '\'') {
      in_str = c;
    } else if (c == '{') {
      ++depth;
    } else if (c == '}') {
      --depth;
      if (depth < 0) {
        return false;
      }
    }
  }
  return depth == 0 && in_str == '\0';
}

// minify-css-safety AC-1: Descendant combinators before pseudo-classes/elements stay intact
TEST(MinifyCss, DescendantPseudoSelectors) {
  using ssg::plugins::minify_css;
  expect_eq("AC-1 :is", minify_css(".parent :is(.a, .b) { color: red; }"),
            ".parent :is(.a,.b){color:red;}");
  expect_eq("AC-1 :focus-visible",
            minify_css(".card :focus-visible { outline: 2px solid blue; }"),
            ".card :focus-visible{outline:2px solid blue;}");
  expect_eq("AC-1 :first-child",
            minify_css(".list :first-child { margin: 0; }"),
            ".list :first-child{margin:0;}");
  expect_eq("AC-1 ::before", minify_css(".box ::before { content: \"\"; }"),
            ".box ::before{content:\"\";}");
  expect_eq("AC-1 :is nested descendant",
            minify_css(":is(.a, .b :hover) { color: red; }"),
            ":is(.a,.b :hover){color:red;}");
  expect_eq("AC-1 comma before pseudo",
            minify_css(".a, :root { color: red; }"),
            ".a,:root{color:red;}");
}

// minify-css-safety AC-2: Declaration colons inside rule blocks drop surrounding whitespace
TEST(MinifyCss, DeclarationColonsMinified) {
  using ssg::plugins::minify_css;
  expect_eq("AC-2 spaces around colon",
            minify_css(".a { color : red ; background : blue ; }"),
            ".a{color:red;background:blue;}");
  expect_eq("AC-2 no trailing semicolon", minify_css(".a { color : red }"),
            ".a{color:red}");
  expect_eq("AC-2 comment with brace in decl",
            minify_css(".a { color : /* { */ red ; }"), ".a{color:red;}");
}

// minify-css-safety AC-3: Nested CSS and @-rules distinguish selector vs declaration colons
TEST(MinifyCss, NestedCssAndAtRules) {
  using ssg::plugins::minify_css;
  expect_eq(
      "AC-3 nested descendant and decl",
      minify_css(".a { color : red; .b :hover { color : blue; } &:hover { "
                 "opacity : 0.8; } }"),
      ".a{color:red;.b :hover{color:blue;}&:hover{opacity:0.8;}}");
  expect_eq("AC-3 :root and media",
            minify_css("  :root { --x : 1; }\n@media (min-width: 900px) and "
                       "(prefers-color-scheme: dark) {\n  .a :focus { color: "
                       "white; }\n}"),
            ":root{--x:1;}@media (min-width:900px) and "
            "(prefers-color-scheme:dark){.a :focus{color:white;}}");
  expect_eq("AC-3 compound pseudo without space",
            minify_css("a:hover::after { content: \"\"; }"),
            "a:hover::after{content:\"\";}");
}

// minify-css-safety AC-4: Quoted strings (incl. escapes) and unquoted url() stay verbatim
TEST(MinifyCss, StringsAndUrlsPreserved) {
  using ssg::plugins::minify_css;
  expect_eq("AC-4 double quoted",
            minify_css(".a::before { content: \"a : b, c; /* keep */\"; }"),
            ".a::before{content:\"a : b, c; /* keep */\";}");
  expect_eq("AC-4 single quoted",
            minify_css(".a::before { content: 'x : y, /* keep */'; }"),
            ".a::before{content:'x : y, /* keep */';}");
  expect_eq("AC-4 escaped quotes",
            minify_css(".a::before { content: \"hi \\\" : \\\" there\"; }"),
            ".a::before{content:\"hi \\\" : \\\" there\";}");
  expect_eq(
      "AC-4 unquoted url",
      minify_css(".bg { background: url(  https://example.com/a/*b*/.png?x=1&y=2  ); }"),
      ".bg{background:url(https://example.com/a/*b*/.png?x=1&y=2);}");
  expect_eq(
      "AC-4 unquoted data url",
      minify_css(".bg { background: url(data:image/svg+xml;utf8,<svg/>); }"),
      ".bg{background:url(data:image/svg+xml;utf8,<svg/>);}");
  expect_eq("AC-4 quoted url",
            minify_css(".bg { background: url( \"a : b.png\" ); }"),
            ".bg{background:url(\"a : b.png\");}");
}

// minify-css-safety AC-5: Comments, whitespace, calc(), and real fluid CSS remain valid
TEST(MinifyCss, CommentsCalcAndRealFluidCss) {
  using ssg::plugins::minify_css;
  expect_eq("AC-5 comments and whitespace",
            minify_css("/* header */\n.a {\n  margin:\t1rem   2rem;\n}\n"),
            ".a{margin:1rem 2rem;}");
  expect_eq("AC-5 calc spaces",
            minify_css(".a { width: calc(100% - 2rem + 4px); }"),
            ".a{width:calc(100% - 2rem + 4px);}");
  expect_eq("AC-5 comment between selector and pseudo",
            minify_css("a/*x*/:hover { color: red; }"),
            "a:hover{color:red;}");
  expect_eq("AC-5 unclosed comment", minify_css(".a { color: red; } /* open"),
            ".a{color:red;}");

#ifdef GHA_SOURCE_DIR
  const std::filesystem::path css_dir =
      std::filesystem::path(GHA_SOURCE_DIR) / "theme" / "fluid" / "assets" / "css";
  for (const char *name : {"tokens.css", "layouts.css", "fluid.css"}) {
    const auto path = css_dir / name;
    std::ifstream in(path, std::ios::binary);
    expect_true(std::string("AC-5 open ") + name, static_cast<bool>(in));
    std::string raw((std::istreambuf_iterator<char>(in)),
                    std::istreambuf_iterator<char>());
    const std::string out = minify_css(raw);
    expect_true(std::string("AC-5 non-empty ") + name, !out.empty());
    expect_true(std::string("AC-5 smaller ") + name, out.size() < raw.size());
    expect_true(std::string("AC-5 balanced ") + name, braces_balanced(out));
    if (std::string_view(name) == "fluid.css") {
      expect_true("AC-5 fluid.css keeps alt-text content",
                  out.find("content:\"\xc2\xbb \" / \"\";") != std::string::npos);
      expect_true("AC-5 fluid.css keeps :is gallery",
                  out.find(":is(.gallery,.gallery-2) figure{") != std::string::npos);
    }
  }
#endif
}

} // namespace

int main() {
  MinifyCss_DescendantPseudoSelectors();
  MinifyCss_DeclarationColonsMinified();
  MinifyCss_NestedCssAndAtRules();
  MinifyCss_StringsAndUrlsPreserved();
  MinifyCss_CommentsCalcAndRealFluidCss();

  if (g_failures > 0) {
    std::cerr << g_failures << " test failure(s).\n";
    return EXIT_FAILURE;
  }
  std::cout << "All CSS minifier tests passed.\n";
  return EXIT_SUCCESS;
}
