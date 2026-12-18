/**
 * SPDX-FileComment: Unit Tests for Static Document Asset Copier
 * SPDX-FileType: SOURCE
 * SPDX-FileContributor: ZHENG Robert
 * SPDX-FileCopyrightText: 2026 ZHENG Robert
 * SPDX-License-Identifier: MIT
 */

#include "core/doc_assets.hpp"

#include <chrono>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <string>
#include <string_view>
#include <system_error>

namespace {

namespace fs = std::filesystem;

#define TEST(suite, name) void suite##_##name()

int g_failures = 0;

void expect_true(std::string_view label, bool cond) {
  if (!cond) {
    std::cerr << "[FAIL] " << label << "\n";
    ++g_failures;
  }
}

void expect_eq_size(std::string_view label, std::size_t actual,
                    std::size_t expected) {
  if (actual != expected) {
    std::cerr << "[FAIL] " << label << "\n  actual:   " << actual
              << "\n  expected: " << expected << "\n";
    ++g_failures;
  }
}

void expect_eq_str(std::string_view label, std::string_view actual,
                   std::string_view expected) {
  if (actual != expected) {
    std::cerr << "[FAIL] " << label << "\n  actual:   " << actual
              << "\n  expected: " << expected << "\n";
    ++g_failures;
  }
}

struct TempDir {
  fs::path path;

  explicit TempDir(std::string_view suffix) {
    const auto stamp =
        std::chrono::steady_clock::now().time_since_epoch().count();
    path = fs::temp_directory_path() /
           ("gha_copy_doc_assets_" + std::to_string(stamp) + "_" +
            std::string(suffix));
    fs::create_directories(path);
  }

  ~TempDir() {
    std::error_code ec;
    fs::remove_all(path, ec);
  }
};

void write_text(const fs::path& p, std::string_view content) {
  fs::create_directories(p.parent_path());
  std::ofstream out(p, std::ios::out | std::ios::binary | std::ios::trunc);
  out << content;
}

std::string read_text(const fs::path& p) {
  std::ifstream in(p, std::ios::in | std::ios::binary);
  return std::string((std::istreambuf_iterator<char>(in)),
                     std::istreambuf_iterator<char>());
}

// copy-doc-assets AC-1: Allowed media extensions are copied preserving relative path and overwriting existing files
TEST(CopyDocAssets, CopiesAllowedExtensionsAndOverwrites) {
  TempDir tmp("ac1");
  const fs::path src = tmp.path / "docs";
  const fs::path out = tmp.path / "public";

  write_text(src / "a.png", "png-data");
  write_text(src / "b.jpg", "jpg-data");
  write_text(src / "c.jpeg", "jpeg-data");
  write_text(src / "d.gif", "gif-data");
  write_text(src / "e.webp", "webp-data");
  write_text(src / "f.avif", "avif-data");
  write_text(src / "architecture" / "00-context.svg", "svg-data");
  write_text(src / "architecture" / "structurizr" / "key.SVG", "upper-svg");
  write_text(src / "nested" / "logo.PNG", "upper-png");
  write_text(src / "favicon.ico", "ico-data");
  write_text(src / "spec.pdf", "pdf-data");

  // Pre-existing file must be overwritten.
  write_text(out / "architecture" / "00-context.svg", "old-svg");

  const std::size_t copied = ssg::core::copy_doc_assets(src, out);
  expect_eq_size("AC-1 copied count", copied, 11);
  expect_true("AC-1 a.png exists", fs::exists(out / "a.png"));
  expect_true("AC-1 key.SVG exists",
              fs::exists(out / "architecture" / "structurizr" / "key.SVG"));
  expect_true("AC-1 logo.PNG exists", fs::exists(out / "nested" / "logo.PNG"));
  expect_true("AC-1 spec.pdf exists", fs::exists(out / "spec.pdf"));
  expect_eq_str("AC-1 overwrite existing",
                read_text(out / "architecture" / "00-context.svg"), "svg-data");
}

// copy-doc-assets AC-2: Disallowed extensions are not copied
TEST(CopyDocAssets, SkipsDisallowedExtensions) {
  TempDir tmp("ac2");
  const fs::path src = tmp.path / "docs";
  const fs::path out = tmp.path / "public";

  write_text(src / "arch.d2", "a -> b");
  write_text(src / "workspace.dsl", "workspace {}");
  write_text(src / "render.sh", "#!/bin/sh");
  write_text(src / "old.md_", "backup");
  write_text(src / "old.htm_", "backup");
  write_text(src / "README.md", "# Title");
  write_text(src / "page.htm", "<p>hi</p>");
  write_text(src / "noext", "plain");

  const std::size_t copied = ssg::core::copy_doc_assets(src, out);
  expect_eq_size("AC-2 copied count is zero", copied, 0);
  expect_true("AC-2 arch.d2 not copied", !fs::exists(out / "arch.d2"));
  expect_true("AC-2 render.sh not copied", !fs::exists(out / "render.sh"));
  expect_true("AC-2 README.md not copied", !fs::exists(out / "README.md"));
  expect_true("AC-2 is_doc_asset_extension rejects .d2",
              !ssg::core::is_doc_asset_extension(".d2"));
  expect_true("AC-2 is_doc_asset_extension rejects empty",
              !ssg::core::is_doc_asset_extension(""));
}

// copy-doc-assets AC-3: Hidden entries, assets dir, nested output_root, and symlinks are skipped
TEST(CopyDocAssets, SkipsHiddenAssetsOutputAndSymlinks) {
  TempDir tmp("ac3");
  const fs::path src = tmp.path / "docs";
  const fs::path out = src / "public";
  const fs::path outside = tmp.path / "outside";

  write_text(src / ".secret.png", "hidden-file");
  write_text(src / ".hidden_dir" / "pic.svg", "hidden-dir");
  write_text(src / "assets" / "theme.png", "assets-dir");
  write_text(src / "nested" / "assets" / "inner.svg", "nested-assets");
  write_text(out / "already.png", "inside-output");
  write_text(src / "keep" / "ok.svg", "keep-me");
  write_text(outside / "leak.png", "outside-file");

  std::error_code ec;
  fs::create_symlink(outside / "leak.png", src / "link.png", ec);
  const bool file_symlink_ok = !ec;
  ec.clear();
  fs::create_directory_symlink(outside, src / "link_dir", ec);
  const bool dir_symlink_ok = !ec;

  const std::size_t copied = ssg::core::copy_doc_assets(src, out);
  expect_eq_size("AC-3 only keep/ok.svg copied", copied, 1);
  expect_true("AC-3 keep/ok.svg copied", fs::exists(out / "keep" / "ok.svg"));
  expect_true("AC-3 hidden file skipped", !fs::exists(out / ".secret.png"));
  expect_true("AC-3 hidden dir skipped",
              !fs::exists(out / ".hidden_dir" / "pic.svg"));
  expect_true("AC-3 assets dir skipped",
              !fs::exists(out / "assets" / "theme.png"));
  expect_true("AC-3 nested assets skipped",
              !fs::exists(out / "nested" / "assets" / "inner.svg"));
  expect_true("AC-3 nested output not re-copied",
              !fs::exists(out / "public" / "already.png"));
  if (file_symlink_ok) {
    expect_true("AC-3 file symlink skipped", !fs::exists(out / "link.png"));
  }
  if (dir_symlink_ok) {
    expect_true("AC-3 dir symlink skipped",
                !fs::exists(out / "link_dir" / "leak.png"));
  }
  expect_eq_size("AC-3 same source and output returns 0",
                 ssg::core::copy_doc_assets(src, src), 0);
}

// copy-doc-assets AC-4: SiteBuilder skips empty subdirectories without renderable files
TEST(CopyDocAssets, SiteBuilderExcludesEmptyDirsFromNav) {
  const fs::path sb_path =
      fs::path(GHA_SOURCE_DIR) / "src" / "core" / "site_builder.cpp";
  const std::string content = read_text(sb_path);
  expect_true("AC-4 site_builder.cpp readable", !content.empty());
  expect_true("AC-4 checks sub.files and sub.subdirs before push_back",
              content.find("!sub.files.empty() || !sub.subdirs.empty()") !=
                  std::string::npos);
  expect_true("AC-4 doc_assets header does not touch DirNode",
              read_text(fs::path(GHA_SOURCE_DIR) / "include" / "core" /
                        "doc_assets.hpp")
                      .find("DirNode") == std::string::npos);
}

// copy-doc-assets AC-5: SiteBuilder::build invokes copy_doc_assets before on_post_build
TEST(CopyDocAssets, SiteBuilderCallsCopyBeforePostBuild) {
  const fs::path sb_path =
      fs::path(GHA_SOURCE_DIR) / "src" / "core" / "site_builder.cpp";
  const std::string content = read_text(sb_path);
  const auto inc_pos = content.find("#include \"core/doc_assets.hpp\"");
  const auto call_pos = content.find(
      "copy_doc_assets(site_ctx.source_root, site_ctx.output_root)");
  const auto post_pos = content.find("on_post_build");
  expect_true("AC-5 includes doc_assets.hpp", inc_pos != std::string::npos);
  expect_true("AC-5 calls copy_doc_assets", call_pos != std::string::npos);
  expect_true("AC-5 calls on_post_build", post_pos != std::string::npos);
  if (call_pos != std::string::npos && post_pos != std::string::npos) {
    expect_true("AC-5 copy_doc_assets runs before on_post_build",
                call_pos < post_pos);
  }
}

}  // namespace

int main() {
  CopyDocAssets_CopiesAllowedExtensionsAndOverwrites();
  CopyDocAssets_SkipsDisallowedExtensions();
  CopyDocAssets_SkipsHiddenAssetsOutputAndSymlinks();
  CopyDocAssets_SiteBuilderExcludesEmptyDirsFromNav();
  CopyDocAssets_SiteBuilderCallsCopyBeforePostBuild();

  if (g_failures != 0) {
    std::cerr << g_failures << " test failure(s).\n";
    return EXIT_FAILURE;
  }
  std::cout << "All copy-doc-assets tests passed.\n";
  return EXIT_SUCCESS;
}
