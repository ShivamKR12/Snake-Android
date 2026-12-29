# main.py
"""
Classic Snake for Android (pygame-ce):
- Unique meadow/olive/apple-red Main Menu, Settings, Pause & Game Over flow
- Persistent settings (Sound ON/OFF, Speed SLOW/NORMAL/FAST)
- Bottom Android navigation-bar swipe guard (swiping up never steers/restarts!)
- Full Android lifecycle & AudioManager audio focus/ducking
"""

import json
import os
import sys
import pygame
from pygame.math import Vector2

from settings import (
    FRAMERATE, VIRTUAL_WIDTH, VIRTUAL_HEIGHT, SWIPE_THRESHOLD,
    COLOR_VIRTUAL, COLOR_GRASS, COLOR_SCORE_TEXT, resource_path
)
from game import MAIN
from android_lifecycle import LifecycleManager, is_back_event, is_edge_touch, open_url

pygame.init()
screen = pygame.display.set_mode((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SCALED | pygame.FULLSCREEN)
current_window_width, current_window_height = screen.get_size()
clock = pygame.time.Clock()
icon_img = pygame.image.load(resource_path('Graphics/icon.png')).convert_alpha()
pygame.display.set_icon(icon_img)

SETTINGS_PATH = os.path.join(os.path.expanduser("~"), ".snake_settings.json")
SPEED_MS = {'SLOW': 200, 'NORMAL': 150, 'FAST': 105}


def load_settings():
    defaults = {'sound': True, 'speed': 'NORMAL'}
    try:
        if os.path.exists(SETTINGS_PATH):
            with open(SETTINGS_PATH, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if 'sound' in data: defaults['sound'] = bool(data['sound'])
                if data.get('speed') in SPEED_MS: defaults['speed'] = data['speed']
    except Exception:
        pass
    return defaults


def save_settings(cfg):
    try:
        with open(SETTINGS_PATH, 'w', encoding='utf-8') as f:
            json.dump(cfg, f)
    except Exception:
        pass


settings = load_settings()
SCREEN_UPDATE = pygame.USEREVENT
main_game = MAIN()

font_path = resource_path('Font/PoetsenOne-Regular.ttf')
title_font = pygame.font.Font(font_path, 104)
btn_font = pygame.font.Font(font_path, 45)
sub_font = pygame.font.Font(font_path, 30)

_menu_shade = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA, 32)
_menu_shade.fill((48, 72, 18, 120))
_settings_shade = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA, 32)
_settings_shade.fill((34, 52, 12, 175))
_pause_shade = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA, 32)
_pause_shade.fill((20, 32, 8, 185))
_menu_apple = pygame.transform.smoothscale(main_game.fruit.image, (72, 72))

screen_state = 'MENU'  # 'MENU', 'SETTINGS', 'PLAYING', 'PAUSED'
settings_return = 'MENU'
menu_buttons = {}
_social_icons = {}
for _k in ('itch', 'github'):
    try:
        _s = pygame.image.load(resource_path(f'Graphics/social/{_k}.png')).convert_alpha()
        _social_icons[_k] = pygame.transform.scale(_s, (74, 74))
    except Exception:
        pass
extra_sounds = {}
for _sn, _fn in (('click', 'click.ogg'), ('gameover', 'gameover.ogg'), ('bgm', 'bgm.ogg')):
    try:
        extra_sounds[_sn] = pygame.mixer.Sound(resource_path(f'Sound/{_fn}'))
    except Exception:
        pass
_pressed_pos = None
_was_game_over = False
touch_start_pos = None
active_finger_id = None
ignored_fingers = set()
input_handled = False


def apply_audio():
    base = 1.0 if settings['sound'] else 0.0
    duck = lifecycle.volume_scale if 'lifecycle' in globals() else 1.0
    vol = max(0.0, min(1.0, base * duck))
    main_game.snake.crunch_sound.set_volume(vol)
    for _k, _snd in extra_sounds.items():
        try:
            _snd.set_volume(vol * (0.25 if _k == 'bgm' else 0.85))
        except Exception:
            pass


def _play_sfx(name):
    snd = extra_sounds.get(name)
    if snd and settings['sound']:
        try:
            snd.play()
        except Exception:
            pass


def set_game_timer(active):
    pygame.time.set_timer(SCREEN_UPDATE, SPEED_MS[settings['speed']] if active else 0)


def _on_pause():
    global touch_start_pos, active_finger_id
    touch_start_pos = None
    active_finger_id = None
    ignored_fingers.clear()
    set_game_timer(False)
    save_settings(settings)


def _on_resume():
    if screen_state == 'PLAYING':
        set_game_timer(True)


lifecycle = LifecycleManager(
    has_audio=True,
    on_pause=_on_pause,
    on_resume=_on_resume,
    on_volume_scale=lambda _s: apply_audio(),
)
apply_audio()
if 'bgm' in extra_sounds:
    try:
        extra_sounds['bgm'].play(-1)
    except Exception:
        pass


def _draw_meadow_btn(label, rect, bg=(122, 168, 42), border=(46, 68, 18), text_col=(255, 255, 240)):
    pressed = bool(_pressed_pos and rect.collidepoint(_pressed_pos))
    elev = 5
    if pressed:
        face = rect.move(0, elev)
        bg_c = tuple(min(255, c + 22) for c in bg)
    else:
        pygame.draw.rect(screen, border, rect.move(0, elev), 0, 18)
        face = rect
        bg_c = bg
    pygame.draw.rect(screen, bg_c, face, 0, 18)
    # Sunlit meadow top sheen
    sheen = pygame.Rect(face.left + 10, face.top + 5, max(1, face.width - 20), max(4, face.height // 3))
    pygame.draw.rect(screen, tuple(min(255, c + 26) for c in bg_c), sheen, 0, 12)
    pygame.draw.rect(screen, border, face, 4, 18)
    txt = btn_font.render(label, True, text_col)
    screen.blit(txt, txt.get_rect(center=face.center))
    menu_buttons[label] = rect


def _draw_menu():
    # Live green meadow checkered backdrop (unique classic Snake look!)
    screen.fill(COLOR_VIRTUAL)
    main_game.draw_grass(screen)
    screen.blit(_menu_shade, (0, 0))

    cx = VIRTUAL_WIDTH // 2
    t_sh = title_font.render("SNAKE", True, (40, 62, 14))
    t_fg = title_font.render("SNAKE", True, (255, 250, 224))
    tr = t_fg.get_rect(center=(cx, 170))
    screen.blit(t_sh, tr.move(5, 5))
    screen.blit(t_fg, tr)

    # Apple emblem under title
    screen.blit(_menu_apple, _menu_apple.get_rect(center=(cx, 264)))

    menu_buttons.clear()
    bw, bh = 374, 86
    _draw_meadow_btn("PLAY", pygame.Rect(cx - bw // 2, 346, bw, bh), bg=(112, 164, 34))
    _draw_meadow_btn("SETTINGS", pygame.Rect(cx - bw // 2, 460, bw, bh), bg=(184, 150, 64), border=(78, 56, 18))
    _draw_meadow_btn("QUIT", pygame.Rect(cx - bw // 2, 574, bw, bh), bg=(204, 68, 50), border=(84, 24, 18))
    if 'itch' in _social_icons:
        _ir = _social_icons['itch'].get_rect(center=(cx - 70, 720))
        screen.blit(_social_icons['itch'], _ir)
        menu_buttons['__ITCH__'] = _ir.inflate(18, 18)
    if 'github' in _social_icons:
        _gr = _social_icons['github'].get_rect(center=(cx + 70, 720))
        screen.blit(_social_icons['github'], _gr)
        menu_buttons['__GITHUB__'] = _gr.inflate(18, 18)


def _draw_settings():
    screen.fill(COLOR_VIRTUAL)
    main_game.draw_grass(screen)
    screen.blit(_settings_shade, (0, 0))

    cx = VIRTUAL_WIDTH // 2
    card = pygame.Rect(cx - 280, 118, 560, 564)
    pygame.draw.rect(screen, (242, 244, 214), card, 0, 26)
    pygame.draw.rect(screen, (54, 78, 20), card, 5, 26)

    t = btn_font.render("SETTINGS", True, (46, 68, 18))
    screen.blit(t, t.get_rect(center=(cx, 194)))

    menu_buttons.clear()
    bw, bh = 440, 86
    _draw_meadow_btn(f"SOUND: {'ON' if settings['sound'] else 'OFF'}", pygame.Rect(cx - bw // 2, 270, bw, bh))
    _draw_meadow_btn(f"SPEED: {settings['speed']}", pygame.Rect(cx - bw // 2, 382, bw, bh), bg=(184, 150, 64), border=(78, 56, 18))
    _draw_meadow_btn("BACK", pygame.Rect(cx - 160, 528, 320, 80), bg=(92, 118, 42))


def _draw_pause():
    screen.fill(COLOR_VIRTUAL)
    main_game.draw_elements(screen)
    screen.blit(_pause_shade, (0, 0))

    cx = VIRTUAL_WIDTH // 2
    t = title_font.render("PAUSED", True, (255, 250, 224))
    screen.blit(t, t.get_rect(center=(cx, 166)))

    menu_buttons.clear()
    bw, bh = 374, 80
    _draw_meadow_btn("RESUME", pygame.Rect(cx - bw // 2, 278, bw, bh), bg=(112, 164, 34))
    _draw_meadow_btn("SETTINGS", pygame.Rect(cx - bw // 2, 382, bw, bh), bg=(184, 150, 64), border=(78, 56, 18))
    _draw_meadow_btn("MAIN MENU", pygame.Rect(cx - bw // 2, 486, bw, bh), bg=(104, 134, 62))
    _draw_meadow_btn("QUIT", pygame.Rect(cx - bw // 2, 590, bw, bh), bg=(204, 68, 50), border=(84, 24, 18))


def _draw_play():
    screen.fill(COLOR_VIRTUAL)
    main_game.draw_elements(screen)
    # Subtle top-left pause pill
    rect = pygame.Rect(18, 18, 90, 48)
    pygame.draw.rect(screen, (54, 78, 20), rect, 0, 16)
    pygame.draw.rect(screen, (242, 244, 214), rect, 3, 16)
    lbl = sub_font.render("II", True, (255, 255, 240))
    screen.blit(lbl, lbl.get_rect(center=rect.center))
    menu_buttons.clear()
    menu_buttons['PAUSE_PILL'] = rect
    if main_game.is_game_over:
        cx = VIRTUAL_WIDTH // 2
        _draw_meadow_btn("RETRY", pygame.Rect(cx - 168, VIRTUAL_HEIGHT // 2 + 86, 158, 70), bg=(112, 164, 34))
        _draw_meadow_btn("MENU", pygame.Rect(cx + 10, VIRTUAL_HEIGHT // 2 + 86, 158, 70), bg=(184, 150, 64), border=(78, 56, 18))


def _handle_menu_tap(pos):
    global screen_state, settings_return, _was_game_over
    for label, rect in list(menu_buttons.items()):
        if rect.collidepoint(pos):
            _play_sfx('click')
            if screen_state == 'MENU':
                if label == 'PLAY':
                    main_game.restart()
                    _was_game_over = False
                    screen_state = 'PLAYING'
                    set_game_timer(True)
                elif label == 'SETTINGS':
                    settings_return = 'MENU'
                    screen_state = 'SETTINGS'
                elif label == 'QUIT':
                    return 'quit'
                elif label == '__ITCH__':
                    open_url('https://shivamkr12.itch.io/')
                elif label == '__GITHUB__':
                    open_url('https://github.com/ShivamKR12/Snake-Android')
            elif screen_state == 'SETTINGS':
                if label.startswith('SOUND:'):
                    settings['sound'] = not settings['sound']
                    apply_audio()
                    save_settings(settings)
                elif label.startswith('SPEED:'):
                    cycle = {'SLOW': 'NORMAL', 'NORMAL': 'FAST', 'FAST': 'SLOW'}
                    settings['speed'] = cycle[settings['speed']]
                    save_settings(settings)
                elif label == 'BACK':
                    screen_state = settings_return
            elif screen_state == 'PAUSED':
                if label == 'RESUME':
                    screen_state = 'PLAYING'
                    set_game_timer(True)
                elif label == 'SETTINGS':
                    settings_return = 'PAUSED'
                    screen_state = 'SETTINGS'
                elif label == 'MAIN MENU':
                    set_game_timer(False)
                    screen_state = 'MENU'
                elif label == 'QUIT':
                    return 'quit'
                elif label == '__ITCH__':
                    open_url('https://shivamkr12.itch.io/')
                elif label == '__GITHUB__':
                    open_url('https://github.com/ShivamKR12/Snake-Android')
            return 'handled'
    return None


def run():
    global touch_start_pos, active_finger_id, input_handled, screen_state, settings_return, _pressed_pos, _was_game_over

    while True:
        res = lifecycle.wait_if_paused(screen, clock, redraw_fn=_draw_play if screen_state == 'PLAYING' else _draw_menu)
        if res == 'quit':
            break

        for event in pygame.event.get():
            if lifecycle.handle_event(event):
                continue

            if event.type == pygame.QUIT:
                save_settings(settings)
                lifecycle.shutdown()
                pygame.quit()
                sys.exit()

            if is_back_event(event):
                if screen_state == 'PLAYING':
                    screen_state = 'PAUSED'
                    set_game_timer(False)
                elif screen_state == 'PAUSED':
                    screen_state = 'PLAYING'
                    set_game_timer(True)
                elif screen_state == 'SETTINGS':
                    screen_state = settings_return
                else:
                    save_settings(settings)
                    lifecycle.shutdown()
                    pygame.quit()
                    sys.exit()
                continue

            if screen_state in ('MENU', 'SETTINGS', 'PAUSED'):
                if event.type == pygame.FINGERDOWN and not is_edge_touch(event, bottom_margin=0.06, top_margin=0.03):
                    _pressed_pos = (event.x * VIRTUAL_WIDTH, event.y * VIRTUAL_HEIGHT)
                elif event.type == pygame.MOUSEBUTTONDOWN and not getattr(event, 'touch', False):
                    _pressed_pos = event.pos
                elif event.type == pygame.FINGERUP and not is_edge_touch(event, bottom_margin=0.06, top_margin=0.03):
                    _pressed_pos = None
                    if _handle_menu_tap((event.x * VIRTUAL_WIDTH, event.y * VIRTUAL_HEIGHT)) == 'quit':
                        save_settings(settings)
                        lifecycle.shutdown()
                        pygame.quit()
                        sys.exit()
                elif event.type == pygame.MOUSEBUTTONUP and not getattr(event, 'touch', False):
                    _pressed_pos = None
                    if _handle_menu_tap(event.pos) == 'quit':
                        save_settings(settings)
                        lifecycle.shutdown()
                        pygame.quit()
                        sys.exit()
                continue

            if event.type == SCREEN_UPDATE and not lifecycle.paused:
                main_game.update()
                if main_game.is_game_over and not _was_game_over:
                    _was_game_over = True
                    _play_sfx('gameover')
                elif not main_game.is_game_over:
                    _was_game_over = False
                input_handled = False

            elif event.type == pygame.FINGERDOWN:
                # Ignore touches in Android bottom nav-bar / top status-bar gesture zones
                if is_edge_touch(event, bottom_margin=0.14, top_margin=0.04):
                    ignored_fingers.add(event.finger_id)
                    continue

                raw_x = event.x * current_window_width
                raw_y = event.y * current_window_height

                if menu_buttons.get('PAUSE_PILL') and menu_buttons['PAUSE_PILL'].inflate(14, 14).collidepoint(raw_x, raw_y):
                    screen_state = 'PAUSED'
                    set_game_timer(False)
                    ignored_fingers.add(event.finger_id)
                    continue

                if main_game.is_game_over:
                    if menu_buttons.get('RETRY') and menu_buttons['RETRY'].collidepoint(raw_x, raw_y):
                        main_game.restart()
                    elif menu_buttons.get('MENU') and menu_buttons['MENU'].collidepoint(raw_x, raw_y):
                        set_game_timer(False)
                        screen_state = 'MENU'
                    ignored_fingers.add(event.finger_id)
                    continue

                if active_finger_id is None:
                    active_finger_id = event.finger_id
                    touch_start_pos = Vector2(raw_x, raw_y)

            elif event.type == pygame.FINGERMOTION:
                if event.finger_id in ignored_fingers:
                    continue
                if event.finger_id == active_finger_id and touch_start_pos is not None:
                    raw_x = event.x * current_window_width
                    raw_y = event.y * current_window_height
                    current_pos = Vector2(raw_x, raw_y)
                    delta = current_pos - touch_start_pos

                    if delta.length() > SWIPE_THRESHOLD:
                        if not input_handled:
                            if abs(delta.x) > abs(delta.y):
                                if delta.x > 0 and main_game.snake.direction.x != -1:
                                    main_game.snake.direction = Vector2(1, 0)
                                    input_handled = True
                                elif delta.x < 0 and main_game.snake.direction.x != 1:
                                    main_game.snake.direction = Vector2(-1, 0)
                                    input_handled = True
                            else:
                                if delta.y > 0 and main_game.snake.direction.y != -1:
                                    main_game.snake.direction = Vector2(0, 1)
                                    input_handled = True
                                elif delta.y < 0 and main_game.snake.direction.y != 1:
                                    main_game.snake.direction = Vector2(0, -1)
                                    input_handled = True
                        touch_start_pos = current_pos

            elif event.type == pygame.FINGERUP:
                if event.finger_id in ignored_fingers:
                    ignored_fingers.discard(event.finger_id)
                    continue
                if event.finger_id == active_finger_id:
                    active_finger_id = None
                    touch_start_pos = None

        if screen_state == 'MENU':
            _draw_menu()
        elif screen_state == 'SETTINGS':
            _draw_settings()
        elif screen_state == 'PAUSED':
            _draw_pause()
        else:
            _draw_play()

        pygame.display.flip()
        clock.tick(FRAMERATE)

    save_settings(settings)
    lifecycle.shutdown()
    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    run()
