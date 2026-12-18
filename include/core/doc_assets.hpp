/**
 * SPDX-FileComment: Static Document Asset Copier Utility
 * SPDX-FileType: SOURCE
 * SPDX-FileContributor: ZHENG Robert
 * SPDX-FileCopyrightText: 2026 ZHENG Robert
 * SPDX-License-Identifier: MIT
 *
 * @file doc_assets.hpp
 * @brief Copies co-located static media files from source_root to output_root.
 */

#pragma once

#include <algorithm>
#include <array>
#include <cctype>
#include <cstddef>
#include <filesystem>
#include <string>
#include <string_view>
#include <system_error>

namespace ssg::core {

namespace detail {

inline bool path_has_prefix(const std::filesystem::path& candidate,
                            const std::filesystem::path& prefix) {
  auto c_it = candidate.begin();
  auto p_it = prefix.begin();
  while (p_it != prefix.end()) {
    if (p_it->empty()) {
      ++p_it;
      continue;
    }
    if (c_it == candidate.end() || *c_it != *p_it) {
      return false;
    }
    ++c_it;
    ++p_it;
  }
  return true;
}

}  // namespace detail

inline bool is_doc_asset_extension(std::string_view ext) {
  if (ext.empty() || ext.size() > 8) {
    return false;
  }
  std::string lower;
  lower.reserve(ext.size());
  for (const char ch : ext) {
    lower.push_back(
        static_cast<char>(std::tolower(static_cast<unsigned char>(ch))));
  }
  static constexpr std::array<std::string_view, 9> kAllowedExtensions{
      ".png",  ".jpg", ".jpeg", ".gif", ".webp",
      ".avif", ".svg", ".ico",  ".pdf"};
  return std::ranges::any_of(
      kAllowedExtensions,
      [&lower](std::string_view allowed) { return lower == allowed; });
}

inline std::size_t copy_doc_assets(const std::filesystem::path& source_root,
                                   const std::filesystem::path& output_root) {
  namespace fs = std::filesystem;
  if (source_root.empty() || output_root.empty()) {
    return 0;
  }

  std::error_code ec;
  const fs::file_status src_status = fs::status(source_root, ec);
  if (ec || !fs::is_directory(src_status)) {
    return 0;
  }

  const fs::path canon_source = fs::weakly_canonical(source_root, ec);
  if (ec || canon_source.empty()) {
    return 0;
  }
  const fs::path canon_output = fs::weakly_canonical(output_root, ec);
  if (ec || canon_output.empty()) {
    return 0;
  }
  if (canon_source == canon_output) {
    return 0;
  }

  std::size_t copied = 0;
  fs::recursive_directory_iterator it(source_root, fs::directory_options::none,
                                      ec);
  const fs::recursive_directory_iterator end;
  if (ec) {
    return 0;
  }

  for (; it != end; it.increment(ec)) {
    if (ec) {
      ec.clear();
      continue;
    }

    const fs::path entry_path = it->path();
    const std::string name = entry_path.filename().string();

    const fs::file_status st = fs::symlink_status(entry_path, ec);
    if (ec) {
      ec.clear();
      continue;
    }

    if (fs::is_symlink(st)) {
      it.disable_recursion_pending();
      continue;
    }

    if (name.starts_with('.')) {
      if (fs::is_directory(st)) {
        it.disable_recursion_pending();
      }
      continue;
    }

    if (fs::is_directory(st)) {
      if (name == "assets") {
        it.disable_recursion_pending();
        continue;
      }
      const fs::path canon_entry = fs::weakly_canonical(entry_path, ec);
      if (!ec && (canon_entry == canon_output ||
                  detail::path_has_prefix(canon_entry, canon_output))) {
        it.disable_recursion_pending();
      }
      ec.clear();
      continue;
    }

    if (!fs::is_regular_file(st)) {
      continue;
    }

    if (!is_doc_asset_extension(entry_path.extension().string())) {
      continue;
    }

    const fs::path rel = fs::relative(entry_path, source_root, ec);
    if (ec || rel.empty() || *rel.begin() == "..") {
      ec.clear();
      continue;
    }

    const fs::path dest = output_root / rel;
    const fs::path dest_parent = dest.parent_path();
    const fs::path canon_dest_parent = fs::weakly_canonical(dest_parent, ec);
    if (ec || !detail::path_has_prefix(canon_dest_parent, canon_output)) {
      ec.clear();
      continue;
    }

    fs::create_directories(dest_parent, ec);
    if (ec) {
      ec.clear();
      continue;
    }

    fs::copy_file(entry_path, dest, fs::copy_options::overwrite_existing, ec);
    if (!ec) {
      ++copied;
    } else {
      ec.clear();
    }
  }

  return copied;
}

}  // namespace ssg::core
