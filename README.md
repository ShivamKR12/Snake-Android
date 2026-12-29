<p align="center">
  <img src="store_assets/banners/github_banner_1280x480.png" alt="Snake Banner" width="100%"/>
</p>

<h1 align="center">Snake</h1>
<p align="center"><b>Grow Long. Stay Sharp.</b></p>

<p align="center">
  <a href="https://shivamkr12.itch.io/snake"><img src="https://img.shields.io/badge/Download_on-itch.io-FA5C5C?style=for-the-badge&logo=itchdotio&logoColor=white" alt="itch.io"/></a>
  <a href="https://shivamkr12.itch.io/"><img src="https://img.shields.io/badge/More_Games-shivamkr12.itch.io-222222?style=for-the-badge&logo=itchdotio&logoColor=FA5C5C" alt="More Games"/></a>
  <a href="https://github.com/ShivamKR12/Snake-Android/releases"><img src="https://img.shields.io/github/v/release/ShivamKR12/Snake-Android?style=for-the-badge&label=APK" alt="Latest Release"/></a>
  <img src="https://img.shields.io/badge/Built_with-pygame--ce_2.5.7-4B8BBE?style=for-the-badge&logo=python&logoColor=white" alt="pygame-ce"/>
</p>

## Gameplay Preview

<p align="center">
  <img src="store_assets/gifs/gameplay.gif" alt="Snake Gameplay GIF" width="320"/>
</p>

## Screenshots

<table><tr><td align="center"><img src="store_assets/screenshots/01_menu.png" width="220" alt="Menu"/><br/><sub>Menu</sub></td><td align="center"><img src="store_assets/screenshots/02_settings.png" width="220" alt="Settings"/><br/><sub>Settings</sub></td><td align="center"><img src="store_assets/screenshots/03_gameplay_1.png" width="220" alt="Gameplay 1"/><br/><sub>Gameplay 1</sub></td><td align="center"><img src="store_assets/screenshots/04_gameplay_2.png" width="220" alt="Gameplay 2"/><br/><sub>Gameplay 2</sub></td></tr></table>

## Features

- Clean checkered meadow visuals with crisp custom snake sprites and crunch SFX
- Three selectable speeds (**SLOW**, **NORMAL**, **FAST**) and Sound toggle in Settings
- Bottom Android navigation-bar swipe guard so pulling up nav never turns the snake
- Instant Retry / Menu game-over flow and Pause menu
- AudioManager focus/ducking and low-CPU background pause

## Controls

Swipe up, down, left, or right in the playfield to steer. Tap **II** in the top-left to pause.

## Publication Assets

All ready-to-upload store materials live in [`store_assets/`](store_assets/):
- `banners/itch_cover_630x500.png` — itch.io cover image
- `banners/playstore_feature_1024x500.png` — Google Play Store feature graphic
- `banners/github_banner_1280x480.png` — GitHub hero banner
- `videos/showcase.mp4` — trimmed H.264 gameplay showcase trailer
- `gifs/gameplay.gif` — optimized animated gameplay preview
- `screenshots/` — clean live Android device captures
- `PUBLISHING_COPY.md` — ready-to-paste itch.io & Play Store descriptions and tags

## Build from Source

Built automatically with **Buildozer + custom `pygame-ce 2.5.7` recipe + 2-tier GitHub Actions caching** (~2–3 min per cached push).

```bash
pip install buildozer
buildozer -v android debug
```

## More Games & Source

- Play all games: [shivamkr12.itch.io](https://shivamkr12.itch.io/)
- This game on itch.io: [https://shivamkr12.itch.io/snake](https://shivamkr12.itch.io/snake)
- GitHub repository: [https://github.com/ShivamKR12/Snake-Android](https://github.com/ShivamKR12/Snake-Android)
