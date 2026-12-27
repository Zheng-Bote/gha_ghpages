cmake_minimum_required(VERSION 3.23)

# cmake -S . -B build 
# cmake --build build -j$(nproc)  --target gh_docs_bot

project(gh_docs_bot
    VERSION 2.2.3
    DESCRIPTION "Static Site Generator"
    HOMEPAGE_URL "https://github.com/Zheng-Bote/gh-docs-bot"
    LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)

# --- Configure (für rz_config.hpp) ---
set(EXECUTABLE_NAME "${PROJECT_NAME}")
set(PROG_LONGNAME "Static Site Generator")
set(PROG_CREATED "2025")
set(PROG_AUTHOR "ZHENG Bote")
set(PROG_ORGANIZATION_NAME "ZHENG Robert")
set(PROG_ORGANIZATION_DOMAIN "net.hase-zheng")
# create rz_config.hpp
add_subdirectory(configure) 

include(FetchContent)

# nlohmann/json via FetchContent (MIT)
FetchContent_Declare(
  nlohmann_json
  GIT_REPOSITORY https://github.com/nlohmann/json.git
  GIT_TAG v3.12.0
)
FetchContent_MakeAvailable(nlohmann_json)

# libcurl via find_package (System-abhängig)
find_package(CURL REQUIRED)

# md4c via FetchContent (MIT)
FetchContent_Declare(
  md4c
  GIT_REPOSITORY https://github.com/mity/md4c.git
  GIT_TAG release-0.5.3
)
FetchContent_MakeAvailable(md4c)

# inifile-cpp via FetchContent (MIT; upstream has no releases/tags, pinned to commit SHA)
FetchContent_Declare(
  inifile-cpp
  GIT_REPOSITORY https://github.com/Rookfighter/inifile-cpp.git
  GIT_TAG 7e49789411beba98ca2c98940c40f7ca7e4b23b5
)
FetchContent_MakeAvailable(inifile-cpp)

# pugixml via FetchContent (MIT)
FetchContent_Declare(
  pugixml
  GIT_REPOSITORY https://github.com/zeux/pugixml.git
  GIT_TAG v1.16
)
FetchContent_MakeAvailable(pugixml)

# zip (MIT; C wrapper around bundled miniz)
FetchContent_Declare(
  libzip
  GIT_REPOSITORY https://github.com/kuba--/zip.git
  GIT_TAG v0.3.16+miniz.3.1.2
)
FetchContent_MakeAvailable(libzip)
# Suppress warnings for the 3rd party zip library
if(TARGET zip)
    target_compile_options(zip PRIVATE -w)
endif()

# --- Main Executable ---
add_executable(${PROJECT_NAME} 
    src/main.cpp
    src/core/site_builder.cpp
)

target_include_directories(${PROJECT_NAME} PRIVATE 
    include
    ${md4c_SOURCE_DIR}/src
    ${inifile-cpp_SOURCE_DIR}/include
)

target_link_libraries(${PROJECT_NAME} PRIVATE 
    nlohmann_json::nlohmann_json 
    ${CMAKE_DL_LIBS}
)

# File suffix of the plugins on this platform (.so, .dylib)
target_compile_definitions(${PROJECT_NAME} PRIVATE
    GHA_PLUGIN_SUFFIX="${CMAKE_SHARED_LIBRARY_SUFFIX}"
)

# --- Plugins ---

# macOS: installed plugins (bin/plugins) find md4c, zip and pugixml in the lib directory.
# On Linux create_appimage.sh and action.yml take care of this.
include(GNUInstallDirs)
if(APPLE)
    set(CMAKE_INSTALL_RPATH "@loader_path/../../${CMAKE_INSTALL_LIBDIR}")
endif()

# Office Plugin (ODT/DOCX)
add_library(plugin_office SHARED src/plugins/office_plugin.cpp)
target_include_directories(plugin_office PRIVATE include ${md4c_SOURCE_DIR}/src)
target_link_libraries(plugin_office PRIVATE pugixml::pugixml zip nlohmann_json::nlohmann_json)
set_target_properties(plugin_office PROPERTIES 
    PREFIX ""
    OUTPUT_NAME "plugin_office"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugins"
)

# Markdown Plugin
add_library(plugin_markdown SHARED src/plugins/markdown_plugin.cpp)
target_include_directories(plugin_markdown PRIVATE include ${md4c_SOURCE_DIR}/src)
target_link_libraries(plugin_markdown PRIVATE md4c-html md4c nlohmann_json::nlohmann_json)
set_target_properties(plugin_markdown PROPERTIES 
    PREFIX ""
    OUTPUT_NAME "plugin_markdown"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugins"
)

# HTML Plugin
add_library(plugin_html SHARED src/plugins/html_plugin.cpp)
target_include_directories(plugin_html PRIVATE include ${md4c_SOURCE_DIR}/src)
target_link_libraries(plugin_html PRIVATE nlohmann_json::nlohmann_json)
set_target_properties(plugin_html PROPERTIES 
    PREFIX ""
    OUTPUT_NAME "plugin_html"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugins"
)

# TOC Plugin
add_library(plugin_toc SHARED src/plugins/toc_plugin.cpp)
target_include_directories(plugin_toc PRIVATE include ${md4c_SOURCE_DIR}/src)
target_link_libraries(plugin_toc PRIVATE nlohmann_json::nlohmann_json)
set_target_properties(plugin_toc PROPERTIES 
    PREFIX ""
    OUTPUT_NAME "plugin_toc"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugins"
)

# AsciiDoc Plugin
add_library(plugin_asciidoc SHARED src/plugins/asciidoc_plugin.cpp)
target_include_directories(plugin_asciidoc PRIVATE include ${md4c_SOURCE_DIR}/src)
target_link_libraries(plugin_asciidoc PRIVATE nlohmann_json::nlohmann_json)
set_target_properties(plugin_asciidoc PROPERTIES 
    PREFIX ""
    OUTPUT_NAME "plugin_asciidoc"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugins"
)

# Search Plugin
add_library(plugin_search SHARED src/plugins/search_plugin.cpp)
target_include_directories(plugin_search PRIVATE include ${md4c_SOURCE_DIR}/src)
target_link_libraries(plugin_search PRIVATE nlohmann_json::nlohmann_json)
set_target_properties(plugin_search PROPERTIES 
    PREFIX ""
    OUTPUT_NAME "plugin_search"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugins"
)

# Sitemap Plugin
add_library(plugin_sitemap SHARED src/plugins/sitemap_plugin.cpp)
target_include_directories(plugin_sitemap PRIVATE include ${md4c_SOURCE_DIR}/src)
target_link_libraries(plugin_sitemap PRIVATE nlohmann_json::nlohmann_json)
set_target_properties(plugin_sitemap PROPERTIES 
    PREFIX ""
    OUTPUT_NAME "plugin_sitemap"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugins"
)

# Mermaid Plugin
add_library(plugin_mermaid SHARED src/plugins/mermaid_plugin.cpp)
target_include_directories(plugin_mermaid PRIVATE include ${md4c_SOURCE_DIR}/src)
target_link_libraries(plugin_mermaid PRIVATE nlohmann_json::nlohmann_json)
set_target_properties(plugin_mermaid PROPERTIES 
    PREFIX ""
    OUTPUT_NAME "plugin_mermaid"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugins"
)

# Breadcrumb Plugin
add_library(plugin_breadcrumb SHARED src/plugins/breadcrumb_plugin.cpp)
target_include_directories(plugin_breadcrumb PRIVATE include ${md4c_SOURCE_DIR}/src)
target_link_libraries(plugin_breadcrumb PRIVATE nlohmann_json::nlohmann_json)
set_target_properties(plugin_breadcrumb PROPERTIES 
    PREFIX ""
    OUTPUT_NAME "plugin_breadcrumb"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugins"
)

# Minify Plugin
add_library(plugin_minify SHARED src/plugins/minify_plugin.cpp)
target_include_directories(plugin_minify PRIVATE include ${md4c_SOURCE_DIR}/src)
target_link_libraries(plugin_minify PRIVATE nlohmann_json::nlohmann_json)
set_target_properties(plugin_minify PROPERTIES 
    PREFIX ""
    OUTPUT_NAME "plugin_minify"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugins"
)

# Reading Time Plugin
add_library(plugin_reading_time SHARED src/plugins/reading_time_plugin.cpp)
target_include_directories(plugin_reading_time PRIVATE include ${md4c_SOURCE_DIR}/src)
target_link_libraries(plugin_reading_time PRIVATE nlohmann_json::nlohmann_json)
set_target_properties(plugin_reading_time PROPERTIES 
    PREFIX ""
    OUTPUT_NAME "plugin_reading_time"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugins"
)

# Shortcode Plugin
add_library(plugin_shortcode SHARED src/plugins/shortcode_plugin.cpp)
target_include_directories(plugin_shortcode PRIVATE include ${md4c_SOURCE_DIR}/src)
target_link_libraries(plugin_shortcode PRIVATE nlohmann_json::nlohmann_json)
set_target_properties(plugin_shortcode PROPERTIES 
    PREFIX ""
    OUTPUT_NAME "plugin_shortcode"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugins"
)

# Info Plugin
add_library(plugin_info SHARED src/plugins/info_plugin.cpp)
target_include_directories(plugin_info PRIVATE include ${md4c_SOURCE_DIR}/src)
target_link_libraries(plugin_info PRIVATE nlohmann_json::nlohmann_json)
set_target_properties(plugin_info PROPERTIES 
    PREFIX ""
    OUTPUT_NAME "plugin_info"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugins"
)

# Emoji Plugin
add_library(plugin_emoji SHARED src/plugins/emoji_plugin.cpp)
target_include_directories(plugin_emoji PRIVATE include ${md4c_SOURCE_DIR}/src)
target_link_libraries(plugin_emoji PRIVATE nlohmann_json::nlohmann_json)
set_target_properties(plugin_emoji PROPERTIES 
    PREFIX ""
    OUTPUT_NAME "plugin_emoji"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugins"
)

# Install rule
install(TARGETS ${PROJECT_NAME} RUNTIME DESTINATION bin)
install(TARGETS plugin_markdown plugin_html plugin_toc plugin_asciidoc plugin_search plugin_sitemap plugin_mermaid plugin_breadcrumb plugin_minify plugin_reading_time plugin_shortcode plugin_office plugin_info plugin_emoji LIBRARY DESTINATION bin/plugins)

# --- Tests ---
include(CTest)
if(BUILD_TESTING)
    add_executable(test_minify_css tests/test_minify_css.cpp)
    target_include_directories(test_minify_css PRIVATE include)
    target_compile_definitions(test_minify_css PRIVATE GHA_SOURCE_DIR="${CMAKE_CURRENT_SOURCE_DIR}")
    target_compile_options(test_minify_css PRIVATE -Wall -Wextra -Wpedantic)
    add_test(NAME test_minify_css COMMAND test_minify_css)

    add_executable(test_copy_doc_assets tests/test_copy_doc_assets.cpp)
    target_include_directories(test_copy_doc_assets PRIVATE include)
    target_compile_definitions(test_copy_doc_assets PRIVATE GHA_SOURCE_DIR="${CMAKE_CURRENT_SOURCE_DIR}")
    target_compile_options(test_copy_doc_assets PRIVATE -Wall -Wextra -Wpedantic)
    add_test(NAME test_copy_doc_assets COMMAND test_copy_doc_assets)

    add_executable(test_markdown_img tests/test_markdown_img.cpp src/plugins/markdown_plugin.cpp)
    target_include_directories(test_markdown_img PRIVATE include ${md4c_SOURCE_DIR}/src)
    target_link_libraries(test_markdown_img PRIVATE md4c nlohmann_json::nlohmann_json)
    target_compile_options(test_markdown_img PRIVATE -Wall -Wextra -Wpedantic -Wno-unused-parameter)
    add_test(NAME test_markdown_img COMMAND test_markdown_img)

    find_package(Python3 COMPONENTS Interpreter)
    if(Python3_FOUND)
        add_test(NAME smoke_plugins
            COMMAND Python3::Interpreter "${CMAKE_CURRENT_SOURCE_DIR}/tests/smoke_plugins.py"
                $<TARGET_FILE:${PROJECT_NAME}> "${CMAKE_BINARY_DIR}/plugins")
    endif()
endif()

