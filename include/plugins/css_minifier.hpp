/**
 * SPDX-FileComment: Stateful CSS Minifier
 * SPDX-FileType: SOURCE
 * SPDX-FileCopyrightText: 2026 ZHENG Robert
 * SPDX-License-Identifier: MIT
 *
 * @file css_minifier.hpp
 * @brief Lightweight, zero-dependency CSS minifier preserving strings, url(),
 *        and descendant combinator spaces before pseudo-selectors.
 */

#pragma once

#include <cctype>
#include <cstddef>
#include <string>
#include <string_view>

namespace ssg::plugins {

namespace detail {

inline bool is_css_ws(char c) noexcept {
  return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\f';
}

inline bool is_ident_char(char c) noexcept {
  const auto uc = static_cast<unsigned char>(c);
  return std::isalnum(uc) != 0 || c == '_' || c == '-';
}

inline bool is_tight_prev(const std::string &out) noexcept {
  if (out.empty()) {
    return true;
  }
  const char prev = out.back();
  return prev == '{' || prev == '}' || prev == ';' || prev == ',' ||
         prev == '(' || prev == ':';
}

inline std::size_t skip_quoted_string(std::string_view input,
                                      std::size_t pos) noexcept {
  const char quote = input[pos++];
  while (pos < input.size()) {
    const char c = input[pos++];
    if (c == '\\' && pos < input.size()) {
      ++pos;
    } else if (c == quote) {
      break;
    }
  }
  return pos;
}

inline std::size_t skip_comment(std::string_view input,
                                std::size_t pos) noexcept {
  pos += 2; // skip "/*"
  while (pos + 1 < input.size()) {
    if (input[pos] == '*' && input[pos + 1] == '/') {
      return pos + 2;
    }
    ++pos;
  }
  return input.size();
}

inline bool is_url_start(std::string_view input, std::size_t pos) noexcept {
  if (pos + 4 > input.size()) {
    return false;
  }
  if (pos > 0 && is_ident_char(input[pos - 1])) {
    return false;
  }
  const auto c0 = static_cast<unsigned char>(input[pos]);
  const auto c1 = static_cast<unsigned char>(input[pos + 1]);
  const auto c2 = static_cast<unsigned char>(input[pos + 2]);
  return std::tolower(c0) == 'u' && std::tolower(c1) == 'r' &&
         std::tolower(c2) == 'l' && input[pos + 3] == '(';
}

// Returns true when the ':' at colon_pos starts a CSS declaration value rather
// than a pseudo-class/element selector (handles nested CSS via balanced scan).
inline bool is_declaration_colon(std::string_view input,
                                 std::size_t colon_pos) noexcept {
  int paren_depth = 0;
  int bracket_depth = 0;
  std::size_t j = colon_pos + 1;
  while (j < input.size()) {
    const char c = input[j];
    if (c == '"' || c == '\'') {
      j = skip_quoted_string(input, j);
      continue;
    }
    if (c == '/' && j + 1 < input.size() && input[j + 1] == '*') {
      j = skip_comment(input, j);
      continue;
    }
    if (c == '(') {
      ++paren_depth;
    } else if (c == ')') {
      if (paren_depth == 0) {
        return false;
      }
      --paren_depth;
    } else if (c == '[') {
      ++bracket_depth;
    } else if (c == ']') {
      if (bracket_depth > 0) {
        --bracket_depth;
      }
    } else if (paren_depth == 0 && bracket_depth == 0) {
      if (c == ';' || c == '}') {
        return true;
      }
      if (c == '{') {
        return false;
      }
    }
    ++j;
  }
  return false;
}

} // namespace detail

inline std::string minify_css(std::string_view input) {
  std::string out;
  out.reserve(input.size());

  bool pending_space = false;
  bool in_decl_value = false;
  int brace_depth = 0;
  int paren_depth = 0;

  auto flush_space = [&]() {
    if (pending_space && !detail::is_tight_prev(out)) {
      out.push_back(' ');
    }
    pending_space = false;
  };

  std::size_t i = 0;
  const std::size_t n = input.size();
  while (i < n) {
    const char c = input[i];

    // 1. Comments outside strings and url(): skip without synthesizing spaces.
    if (c == '/' && i + 1 < n && input[i + 1] == '*') {
      i = detail::skip_comment(input, i);
      continue;
    }

    // 2. Quoted strings: preserve verbatim including escapes.
    if (c == '"' || c == '\'') {
      flush_space();
      const std::size_t end = detail::skip_quoted_string(input, i);
      out.append(input.substr(i, end - i));
      i = end;
      continue;
    }

    // 3. Whitespace: collapse to a single pending space flag.
    if (detail::is_css_ws(c)) {
      if (!out.empty()) {
        pending_space = true;
      }
      ++i;
      continue;
    }

    // 4. url(...): preserve quoted or unquoted content verbatim.
    if (detail::is_url_start(input, i)) {
      flush_space();
      out.append(input.substr(i, 4)); // "url("
      i += 4;
      while (i < n && detail::is_css_ws(input[i])) {
        ++i;
      }
      if (i < n && (input[i] == '"' || input[i] == '\'')) {
        const std::size_t end = detail::skip_quoted_string(input, i);
        out.append(input.substr(i, end - i));
        i = end;
        while (i < n && detail::is_css_ws(input[i])) {
          ++i;
        }
        if (i < n && input[i] == ')') {
          out.push_back(')');
          ++i;
        }
      } else {
        const std::size_t start = i;
        while (i < n && input[i] != ')') {
          if (input[i] == '\\' && i + 1 < n) {
            i += 2;
          } else {
            ++i;
          }
        }
        std::size_t end = i;
        while (end > start && detail::is_css_ws(input[end - 1])) {
          --end;
        }
        out.append(input.substr(start, end - start));
        if (i < n && input[i] == ')') {
          out.push_back(')');
          ++i;
        }
      }
      continue;
    }

    // 5. Structural delimiters: drop space before and after.
    if (c == '{' || c == '}' || c == ';' || c == ',') {
      pending_space = false;
      out.push_back(c);
      if (c == '{') {
        ++brace_depth;
        in_decl_value = false;
      } else if (c == '}') {
        if (brace_depth > 0) {
          --brace_depth;
        }
        in_decl_value = false;
      } else if (c == ';' && paren_depth == 0) {
        in_decl_value = false;
      }
      ++i;
      continue;
    }

    // 6. Parentheses: keep space before '(' (e.g. `@media (min-width:...)`),
    //    drop space right before ')'.
    if (c == '(') {
      flush_space();
      out.push_back('(');
      ++paren_depth;
      ++i;
      continue;
    }
    if (c == ')') {
      pending_space = false;
      out.push_back(')');
      if (paren_depth > 0) {
        --paren_depth;
      }
      ++i;
      continue;
    }

    // 7. Colon: distinguish declaration separator from pseudo-selector colon.
    if (c == ':') {
      if (!in_decl_value && brace_depth > 0 && paren_depth == 0 &&
          detail::is_declaration_colon(input, i)) {
        pending_space = false;
        out.push_back(':');
        in_decl_value = true;
      } else {
        // Selector colon or colon inside (...) / declaration value: keep a
        // preceding descendant-combinator space if present.
        flush_space();
        out.push_back(':');
      }
      ++i;
      continue;
    }

    flush_space();
    out.push_back(c);
    ++i;
  }

  return out;
}

} // namespace ssg::plugins
