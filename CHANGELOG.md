# Changelog — `Snake-Android`

All notable changes to this project are documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versioning follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Complete version control & release governance (`.gitignore`, `.gitattributes`, `VERSIONING.md`, `CONTRIBUTING.md`, `CHANGELOG.md`).

## [2.1.0] - 2026-12-30

### Changed & Added
- Changed `CELL_SIZE` `30 → 40` (`800×800`) for exact 1:1 sprite-to-grid alignment
- Added `click.ogg`, `gameover.ogg`, and compressed `bgm.ogg`
- Upgraded meadow 3D tactile buttons with top sheen & cached overlays

### Fixed (CI)
- Replaced missing `curl`/`unzip` with Python stdlib `urllib.request` + `zipfile` in `.github/workflows/build.yml` for reliable automated itch.io deploys inside `kivy/buildozer:latest`.

## [2.0.0] - 2026-12-29

### Added
- Unique meadow Main Menu/Settings/Pause flow
- Bottom gesture-bar guard & bespoke pixel-art social badges

## [1.0.0]

- Initial Android port packaged with Buildozer + `pygame-ce`.
