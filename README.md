<p align="center">
  <img src="store_assets/banners/github_banner_1280x480.png" alt="Snake Banner" width="100%"/>
</p>

<h1 align="center">Snake</h1>
<p align="center"><b>Grow Long. Stay Sharp. Classic Meadow Arcade.</b></p>

<p align="center">
  <a href="https://shivamkr12.itch.io/snake"><img src="https://img.shields.io/badge/Download_on-itch.io-FA5C5C?style=for-the-badge&logo=itchdotio&logoColor=white" alt="itch.io"/></a>
  <a href="https://shivamkr12.itch.io/"><img src="https://img.shields.io/badge/More_Games-shivamkr12.itch.io-222222?style=for-the-badge&logo=itchdotio&logoColor=FA5C5C" alt="More Games"/></a>
  <a href="https://github.com/ShivamKR12/Snake-Android/releases"><img src="https://img.shields.io/github/v/release/ShivamKR12/Snake-Android?style=for-the-badge&label=APK" alt="Latest Release"/></a>
  <img src="https://img.shields.io/badge/Built_with-pygame--ce_2.5.7-4B8BBE?style=for-the-badge&logo=python&logoColor=white" alt="pygame-ce"/>
</p>

**Available Platforms:** Android & Desktop (Windows)

> **Unsigned Desktop Build Notice:** Desktop builds are unsigned — Windows may show a SmartScreen warning. Choose **More info → Run anyway**, or inspect the source code on GitHub.

## Gameplay Preview

<p align="center">
  <img src="store_assets/gifs/gameplay.gif" alt="Snake Gameplay GIF" width="300"/>
</p>

## Screenshots

<table><tr><td align="center"><img src="store_assets/screenshots/01_menu.png" width="220" alt="Menu"/><br/><sub>Menu</sub></td><td align="center"><img src="store_assets/screenshots/02_settings.png" width="220" alt="Settings"/><br/><sub>Settings</sub></td><td align="center"><img src="store_assets/screenshots/03_gameplay_1.png" width="220" alt="Gameplay 1"/><br/><sub>Gameplay 1</sub></td><td align="center"><img src="store_assets/screenshots/04_gameplay_2.png" width="220" alt="Gameplay 2"/><br/><sub>Gameplay 2</sub></td></tr></table>

## Features

- Native **1:1 `40×40` cell alignment** (`800×800` virtual board, `v2.1.0`) — zero sprite overflow or resampling blur
- Glossy sunlit meadow 3D tactile buttons with press-sink feel & cached semi-transparent overlays (`v2.1.0`)
- Full audio pack (`v2.1.0`): `crunch.wav`, `click.ogg`, `gameover.ogg`, and looping arcade `bgm.ogg`
- Speed modes (`SLOW` / `NORMAL` / `FAST`) + Android bottom navigation-bar swipe guard

## Controls

Swipe up, down, left, or right inside the board to steer. Tap **II** (top-left) or press **Back** to pause.

## Build from Source

Built automatically via GitHub Actions with **Buildozer + custom `pygame-ce 2.5.7` recipe + 2-tier caching** (~2–3 min per cached push).

```bash
pip install buildozer
buildozer -v android debug
```

## Version Control & Contributing

- [`VERSIONING.md`](VERSIONING.md) — complete SemVer, branching, commit, secret hygiene, and release rules
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — pull request & local verification workflow
- [`CHANGELOG.md`](CHANGELOG.md) — release history (`v2.1.0`, `v2.0.0`, `v1.0.0`)

## More Games & Source

- Play all games: [shivamkr12.itch.io](https://shivamkr12.itch.io/)
- This game on itch.io: [https://shivamkr12.itch.io/snake](https://shivamkr12.itch.io/snake)
- GitHub repository: [https://github.com/ShivamKR12/Snake-Android](https://github.com/ShivamKR12/Snake-Android)
