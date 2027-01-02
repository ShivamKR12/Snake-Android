# Changelog — `Snake-Android`

## [2.3.0] - 2027-01-02
- Brightened outer edge-to-edge meadow checkerboard & light sunlit overlays.
- Replaced brownish-gold buttons and dark shades with crisp meadow-green, sky-teal, coral, and apple-red styling + standard red/white itch.io icon.

All notable changes to this project are documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versioning follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Complete version control & release governance (`.gitignore`, `.gitattributes`, `VERSIONING.md`, `CONTRIBUTING.md`, `CHANGELOG.md`).

## [2.2.0] - 2026-12-30

### Added & Changed
- Added seamless edge-to-edge meadow checkerboard outer backdrop with moss/gold frame around the playfield (zero black bars).
- Updated Main Menu hero graphic to show the snake (tail, body, head) chasing the apple on the right.
- Scaled up board readability to a bigger, crisper 1:1 `14x14` (`560x560`, `40px` cell) layout.
- Added a 2-turn `deque` direction queue and unified `_to_board_pos()` coordinate mapping to eliminate dropped rapid turns and sluggish touch response.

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
