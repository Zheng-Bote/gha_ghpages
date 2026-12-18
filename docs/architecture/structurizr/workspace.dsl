workspace "gha_ghpages" "System Context für gh_docs_bot (Static Site Generator)" {

    model {
        author = person "Autor:in / Maintainer" "Schreibt Dokumentation in Markdown, HTML, AsciiDoc oder ODT/DOCX und verwaltet Releases."
        reader = person "Leser:in" "Liest die veröffentlichte statische Dokumentationsseite im Browser."

        ssg = softwareSystem "gh_docs_bot (gha_ghpages)" "C++23 Static Site Generator mit 14 dynamischen Plugins, Fluid-Theme und Composite GitHub Action." {
            tags "SystemInScope"
        }

        gh_actions = softwareSystem "GitHub Actions" "Führt Consumer-Workflows (action.yml) sowie CI-/Release-Workflows auf Ubuntu-Runnern aus." {
            tags "External"
        }
        gh_releases = softwareSystem "GitHub Releases" "Speichert SSG_gh_docs_bot-x86_64.AppImage, plugins.tar.gz, SHA256SUMS und SBOMs." {
            tags "External"
        }
        gh_pages = softwareSystem "GitHub Pages" "Hostet die generierte statische Website." {
            tags "External"
        }
        asciidoctor = softwareSystem "asciidoctor CLI" "Optionales externes Werkzeug zum Rendern von .adoc-Dateien über popen." {
            tags "External"
        }

        author -> ssg "Ruft CLI lokal auf (config.cfg, docs/)" "CLI"
        author -> gh_actions "Löst Builds und Releases aus" "HTTPS / Git"
        gh_actions -> gh_releases "Lädt AppImage, plugins.tar.gz und SHA256SUMS" "HTTPS"
        gh_actions -> ssg "Führt Composite Action / AppImage aus" "AppRun / Bash"
        ssg -> asciidoctor "Konvertiert .adoc-Dateien (optional)" "popen"
        gh_actions -> gh_pages "Deployt generiertes public/-Verzeichnis" "Git / HTTPS"
        reader -> gh_pages "Ruft statische Dokumentation ab" "HTTPS"
    }

    views {
        systemContext ssg "SystemContext" "System Context – gh_docs_bot" {
            include *
            autolayout tb
        }

        styles {
            element "Person" {
                shape Person
                background "#eef2f7"
                color "#2d3142"
                stroke "#2d3142"
            }
            element "SystemInScope" {
                shape RoundedBox
                background "#fff3ef"
                color "#2d3142"
                stroke "#bf4520"
            }
            element "External" {
                shape RoundedBox
                background "#f1f3f5"
                color "#2d3142"
                stroke "#5a6580"
                border Dashed
            }
            relationship "Relationship" {
                color "#4f5d75"
                thickness 2
            }
        }
    }

}
