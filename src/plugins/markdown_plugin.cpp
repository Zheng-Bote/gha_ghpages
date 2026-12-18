/**
 * SPDX-FileComment: Markdown Plugin Implementation
 * SPDX-FileType: SOURCE
 * SPDX-FileContributor: ZHENG Robert
 * SPDX-FileCopyrightText: 2026 ZHENG Robert
 * SPDX-License-Identifier: MIT
 *
 * @file markdown_plugin.cpp
 * @brief Implementation of the Markdown Plugin using md4c.
 * @version 0.1.2
 * @date 2026-02-07
 *
 * @author ZHENG Robert (robert@hase-zheng.net)
 * @copyright Copyright (c) 2026 ZHENG Robert
 *
 * @license MIT License
 */

#include "plugins/markdown_plugin.hpp"
#include <array>
#include <cctype>
#include <format>
#include <md4c.h>
#include <sstream>
#include <string_view>

namespace ssg::plugins {

class MarkdownRenderer : public core::IRenderer {
  core::IPluginHost &host;

  struct RenderState {
    core::IPluginHost &host;
    model::PageContext &ctx;
    std::ostream &out;
    int image_nesting_level = 0;
    bool image_open = false;
  };

  static void append_escaped_html(std::ostream &out, const char *text,
                                  MD_SIZE size) {
    for (MD_SIZE i = 0; i < size; ++i) {
      switch (text[i]) {
      case '<':
        out << "&lt;";
        break;
      case '>':
        out << "&gt;";
        break;
      case '&':
        out << "&amp;";
        break;
      case '"':
        out << "&quot;";
        break;
      default:
        out << text[i];
        break;
      }
    }
  }

  static void append_md_attribute(std::ostream &out, const MD_ATTRIBUTE &attr) {
    if (attr.text == nullptr || attr.size == 0) {
      return;
    }
    if (attr.substr_offsets == nullptr || attr.substr_types == nullptr) {
      append_escaped_html(out, attr.text, attr.size);
      return;
    }
    for (unsigned i = 0; attr.substr_offsets[i] < attr.size; ++i) {
      const MD_TEXTTYPE sub_type = attr.substr_types[i];
      const MD_OFFSET off = attr.substr_offsets[i];
      const MD_SIZE len = attr.substr_offsets[i + 1] - off;
      if (sub_type == MD_TEXT_NULLCHAR) {
        out << "\xEF\xBF\xBD";
      } else if (sub_type == MD_TEXT_ENTITY) {
        out.write(attr.text + off, static_cast<std::streamsize>(len));
      } else {
        append_escaped_html(out, attr.text + off, len);
      }
    }
  }

  static bool is_safe_image_src(const MD_ATTRIBUTE &attr) {
    if (attr.text == nullptr || attr.size == 0) {
      return false;
    }
    std::string cleaned;
    cleaned.reserve(attr.size);
    for (MD_SIZE i = 0; i < attr.size; ++i) {
      const unsigned char ch = static_cast<unsigned char>(attr.text[i]);
      if (ch <= 0x20) {
        continue;
      }
      cleaned.push_back(static_cast<char>(std::tolower(ch)));
    }
    if (cleaned.empty()) {
      return false;
    }
    // Block entity-obfuscated schemes (e.g. "&#106;avascript:", "java&colon;").
    const auto first_delim = cleaned.find_first_of("/?");
    const std::string_view before_delim(
        cleaned.data(),
        first_delim == std::string::npos ? cleaned.size() : first_delim);
    if (before_delim.find('&') != std::string_view::npos) {
      return false;
    }
    const auto sep = cleaned.find_first_of(":/?#");
    if (sep == std::string::npos || cleaned[sep] != ':') {
      return true; // Relative URL or path without scheme
    }
    const std::string_view scheme(cleaned.data(), sep);
    if (scheme == "http" || scheme == "https") {
      return true;
    }
    if (scheme == "data") {
      static constexpr std::array<std::string_view, 5> kSafeDataPrefixes{
          "data:image/png;", "data:image/jpeg;", "data:image/gif;",
          "data:image/webp;", "data:image/avif;"};
      for (const auto prefix : kSafeDataPrefixes) {
        if (std::string_view(cleaned).starts_with(prefix)) {
          return true;
        }
      }
    }
    return false;
  }

  // --- Blocks ---

  static int enter_block(MD_BLOCKTYPE type, void *detail, void *userdata) {
    auto *state = static_cast<RenderState *>(userdata);
    if (state->host.dispatch_md_enter(type, detail, state->ctx, state->out))
      return 0;

    switch (type) {
    case MD_BLOCK_DOC:
      break; // Root
    case MD_BLOCK_QUOTE:
      state->out << "<blockquote>\n";
      break;
    case MD_BLOCK_UL:
      state->out << "<ul>\n";
      break;
    case MD_BLOCK_OL:
      state->out << "<ol>\n";
      break;
    case MD_BLOCK_LI:
      state->out << "<li>";
      break;
    case MD_BLOCK_HR:
      state->out << "<hr>\n";
      break;
    case MD_BLOCK_H: {
      auto *h_detail = static_cast<MD_BLOCK_H_DETAIL *>(detail);
      state->out << "<h" << h_detail->level << ">";
      break;
    }
    case MD_BLOCK_CODE:
      state->out << "<pre><code>";
      break;
    case MD_BLOCK_P:
      state->out << "<p>";
      break;

    // --- Table Support ---
    case MD_BLOCK_TABLE:
      state->out << "<table class=\"table\">\n";
      break;
    case MD_BLOCK_THEAD:
      state->out << "<thead>\n";
      break;
    case MD_BLOCK_TBODY:
      state->out << "<tbody>\n";
      break;
    case MD_BLOCK_TR:
      state->out << "<tr>\n";
      break;
    case MD_BLOCK_TH:
    case MD_BLOCK_TD: {
      auto *cell = static_cast<MD_BLOCK_TD_DETAIL *>(detail);
      state->out << (type == MD_BLOCK_TH ? "<th" : "<td");

      // Handle Alignment
      if (cell->align != MD_ALIGN_DEFAULT) {
        state->out << " style=\"text-align:";
        switch (cell->align) {
        case MD_ALIGN_LEFT:
          state->out << "left";
          break;
        case MD_ALIGN_CENTER:
          state->out << "center";
          break;
        case MD_ALIGN_RIGHT:
          state->out << "right";
          break;
        default:
          break;
        }
        state->out << "\"";
      }
      state->out << ">";
      break;
    }

    default:
      break;
    }
    return 0;
  }

  static int leave_block(MD_BLOCKTYPE type, void *detail, void *userdata) {
    auto *state = static_cast<RenderState *>(userdata);
    if (state->host.dispatch_md_leave(type, detail, state->ctx, state->out))
      return 0;

    switch (type) {
    case MD_BLOCK_DOC:
      break;
    case MD_BLOCK_QUOTE:
      state->out << "</blockquote>\n";
      break;
    case MD_BLOCK_UL:
      state->out << "</ul>\n";
      break;
    case MD_BLOCK_OL:
      state->out << "</ol>\n";
      break;
    case MD_BLOCK_LI:
      state->out << "</li>\n";
      break;
    case MD_BLOCK_H: {
      auto *h_detail = static_cast<MD_BLOCK_H_DETAIL *>(detail);
      state->out << "</h" << h_detail->level << ">\n";
      break;
    }
    case MD_BLOCK_CODE:
      state->out << "</code></pre>\n";
      break;
    case MD_BLOCK_P:
      state->out << "</p>\n";
      break;

    // --- Table Support ---
    case MD_BLOCK_TABLE:
      state->out << "</table>\n";
      break;
    case MD_BLOCK_THEAD:
      state->out << "</thead>\n";
      break;
    case MD_BLOCK_TBODY:
      state->out << "</tbody>\n";
      break;
    case MD_BLOCK_TR:
      state->out << "</tr>\n";
      break;
    case MD_BLOCK_TH:
      state->out << "</th>\n";
      break;
    case MD_BLOCK_TD:
      state->out << "</td>\n";
      break;

    default:
      break;
    }
    return 0;
  }

  // --- Spans (Links, Bold, Italic) ---

  static int enter_span(MD_SPANTYPE type, void *detail, void *userdata) {
    auto *state = static_cast<RenderState *>(userdata);
    if (state->image_nesting_level > 0) {
      if (type == MD_SPAN_IMG) {
        ++state->image_nesting_level;
      }
      return 0;
    }

    switch (type) {
    case MD_SPAN_EM:
      state->out << "<em>";
      break;
    case MD_SPAN_STRONG:
      state->out << "<strong>";
      break;
    case MD_SPAN_A: {
      auto *a_detail = (MD_SPAN_A_DETAIL *)detail;
      std::string href(a_detail->href.text, a_detail->href.size);
      state->out << std::format("<a href=\"{}\">", href);
      break;
    }
    case MD_SPAN_IMG: {
      const auto *img_detail = static_cast<const MD_SPAN_IMG_DETAIL *>(detail);
      state->image_nesting_level = 1;
      if (img_detail != nullptr && is_safe_image_src(img_detail->src)) {
        state->image_open = true;
        state->out << "<img src=\"";
        append_md_attribute(state->out, img_detail->src);
        state->out << "\" alt=\"";
      } else {
        state->image_open = false;
      }
      break;
    }
    case MD_SPAN_CODE:
      state->out << "<code>";
      break;
    default:
      break;
    }
    return 0;
  }

  static int leave_span(MD_SPANTYPE type, void *detail, void *userdata) {
    auto *state = static_cast<RenderState *>(userdata);
    if (state->image_nesting_level > 0) {
      if (type == MD_SPAN_IMG) {
        --state->image_nesting_level;
        if (state->image_nesting_level == 0 && state->image_open) {
          const auto *img_detail =
              static_cast<const MD_SPAN_IMG_DETAIL *>(detail);
          state->out << "\"";
          if (img_detail != nullptr && img_detail->title.text != nullptr &&
              img_detail->title.size > 0) {
            state->out << " title=\"";
            append_md_attribute(state->out, img_detail->title);
            state->out << "\"";
          }
          state->out << ">";
          state->image_open = false;
        }
      }
      return 0;
    }
    switch (type) {
    case MD_SPAN_EM:
      state->out << "</em>";
      break;
    case MD_SPAN_STRONG:
      state->out << "</strong>";
      break;
    case MD_SPAN_A:
      state->out << "</a>";
      break;
    case MD_SPAN_CODE:
      state->out << "</code>";
      break;
    default:
      break;
    }
    return 0;
  }

  // --- Text ---

  static int text(MD_TEXTTYPE type, const char *text, MD_SIZE size,
                  void *userdata) {
    auto *state = static_cast<RenderState *>(userdata);
    if (state->image_nesting_level > 0) {
      if (!state->image_open) {
        return 0;
      }
      if (type == MD_TEXT_NULLCHAR) {
        state->out << "\xEF\xBF\xBD";
      } else if (type == MD_TEXT_ENTITY) {
        state->out.write(text, static_cast<std::streamsize>(size));
      } else if (type == MD_TEXT_BR || type == MD_TEXT_SOFTBR) {
        state->out << ' ';
      } else {
        append_escaped_html(state->out, text, size);
      }
      return 0;
    }
    if (state->host.dispatch_md_text(type, text, size, state->ctx, state->out))
      return 0;

    if (type == MD_TEXT_HTML || type == MD_TEXT_ENTITY) {
      // Raw HTML or Entity -> Do not escape
      state->out.write(text, static_cast<std::streamsize>(size));
    } else {
      append_escaped_html(state->out, text, size);
    }
    return 0;
  }

public:
  MarkdownRenderer(core::IPluginHost &h) : host(h) {}

  std::expected<std::string, std::string>
  render(model::PageContext &ctx) override {
    std::stringstream out;
    RenderState state{host, ctx, out, 0, false};

    MD_PARSER parser = {0,          MD_DIALECT_GITHUB, enter_block, leave_block,
                        enter_span, leave_span,        text,        nullptr,
                        nullptr};

    int ret = md_parse(ctx.raw_content.c_str(), ctx.raw_content.size(), &parser,
                       &state);

    if (ret != 0)
      return std::unexpected("Markdown parsing failed");
    return out.str();
  }
};

std::unique_ptr<core::IRenderer>
MarkdownPlugin::create_renderer(const std::string &extension) {
  if (extension == ".md" || extension == ".markdown") {
    return std::make_unique<MarkdownRenderer>(host);
  }
  return nullptr;
}

} // namespace ssg::plugins

// --- Factory Functions ---

extern "C" ssg::core::IPlugin *create_plugin(ssg::core::IPluginHost *host) {
  return new ssg::plugins::MarkdownPlugin(*host);
}

extern "C" void destroy_plugin(ssg::core::IPlugin *plugin) { delete plugin; }