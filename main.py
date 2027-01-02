# main.py
"""
Classic Snake for Android (pygame-ce):
- Native 1:1 40px sprites on a bigger, easier-to-read 14x14 (560x560) board
- Seamless edge-to-edge meadow backdrop (zero black letterbox bars!)
- Direction input queue (2-turn buffer) for snappy zero-dropped-swipe steering
- Main Menu shows snake chasing the apple + glossy 3D tactile meadow UI
- Full audio pack (crunch, click, gameover, looping BGM) & Android lifecycle
"""

from collections import deque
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
_info = pygame.display.Info()
_phys_w = _info.current_w if _info.current_w > 0 else 1080
_phys_h = _info.current_h if _info.current_h > 0 else 2340
if _phys_h >= _phys_w:
    FULL_W = VIRTUAL_WIDTH
    FULL_H = max(VIRTUAL_HEIGHT, int(round(VIRTUAL_WIDTH * (_phys_h / float(_phys_w)))))
else:
    FULL_H = VIRTUAL_HEIGHT
    FULL_W = max(VIRTUAL_WIDTH, int(round(VIRTUAL_HEIGHT * (_phys_w / float(_phys_h)))))

screen = pygame.display.set_mode((FULL_W, FULL_H), pygame.SCALED | pygame.FULLSCREEN)
board_surf = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT)).convert()
BOARD_OX = (FULL_W - VIRTUAL_WIDTH) // 2
BOARD_OY = (FULL_H - VIRTUAL_HEIGHT) // 2

clock = pygame.time.Clock()
icon_img = pygame.image.load(resource_path('Graphics/icon.png')).convert_alpha()
pygame.display.set_icon(icon_img)

SETTINGS_PATH = os.path.join(os.path.expanduser("~"), ".snake_settings.json")
SPEED_MS = {'SLOW': 195, 'NORMAL': 142, 'FAST': 98}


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
title_font = pygame.font.Font(font_path, 78)
btn_font = pygame.font.Font(font_path, 34)
sub_font = pygame.font.Font(font_path, 22)

# Pre-baked seamless bright sunlit meadow edge-to-edge backdrop (zero dark bars, zero gold!)
_outer_bg = pygame.Surface((FULL_W, FULL_H)).convert()
for _y in range(0, FULL_H, 40):
    for _x in range(0, FULL_W, 40):
        _col = (154, 198, 56) if ((_x // 40 + _y // 40) % 2 == 0) else (164, 206, 62)
        pygame.draw.rect(_outer_bg, _col, (_x, _y, 40, 40))
# Crisp light cream-meadow border around the centered playfield
_frame_rect = pygame.Rect(BOARD_OX - 6, BOARD_OY - 6, VIRTUAL_WIDTH + 12, VIRTUAL_HEIGHT + 12)
pygame.draw.rect(_outer_bg, (244, 250, 224), _frame_rect, 0, 14)
pygame.draw.rect(_outer_bg, (94, 146, 40), _frame_rect, 3, 14)

_menu_shade = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA, 32)
_menu_shade.fill((240, 249, 218, 128))
_settings_shade = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA, 32)
_settings_shade.fill((236, 246, 212, 168))
_pause_shade = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA, 32)
_pause_shade.fill((234, 246, 210, 174))

# Main menu hero duo: snake head (with body/tail) on the left chasing the apple on the right!
_menu_apple = pygame.transform.smoothscale(main_game.fruit.image, (58, 58))
_menu_head = pygame.transform.smoothscale(main_game.snake.head_right, (58, 58))
_menu_body = pygame.transform.smoothscale(main_game.snake.body_horizontal, (58, 58))
_menu_tail = pygame.transform.smoothscale(main_game.snake.tail_left, (58, 58))

screen_state = 'MENU'  # 'MENU', 'SETTINGS', 'PLAYING', 'PAUSED'
settings_return = 'MENU'
menu_buttons = {}
_social_icons = {}
for _k in ('itch', 'github'):
    try:
        _s = pygame.image.load(resource_path(f'Graphics/social/{_k}.png')).convert_alpha()
        _social_icons[_k] = pygame.transform.scale(_s, (56, 56))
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
_dir_queue = deque(maxlen=2)
touch_start_pos = None
active_finger_id = None
ignored_fingers = set()


def _to_board_pos(event):
    """Unified touch/mouse coordinate converter into the 560x560 board surface."""
    if hasattr(event, 'x') and hasattr(event, 'y'):
        return (event.x * FULL_W - BOARD_OX, event.y * FULL_H - BOARD_OY)
    return (event.pos[0] - BOARD_OX, event.pos[1] - BOARD_OY)


def _queue_direction(new_dir):
    ref_dir = _dir_queue[-1] if _dir_queue else main_game.snake.direction
    # Ignore duplicates or immediate 180-degree reversals
    if new_dir == ref_dir:
        return
    if ref_dir != Vector2(0, 0) and new_dir == -ref_dir:
        return
    _dir_queue.append(new_dir)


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
    global touch_start_pos, active_finger_id, _pressed_pos
    touch_start_pos = None
    active_finger_id = None
    _pressed_pos = None
    ignored_fingers.clear()
    _dir_queue.clear()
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


def _draw_meadow_btn(label, rect, bg=(96, 168, 42), border=(255, 255, 255), text_col=(255, 255, 255)):
    pressed = bool(_pressed_pos and rect.collidepoint(_pressed_pos))
    elev = 4
    lip = tuple(max(0, c - 36) for c in bg)
    if pressed:
        face = rect.move(0, elev)
        bg_c = tuple(min(255, c + 18) for c in bg)
    else:
        pygame.draw.rect(board_surf, lip, rect.move(0, elev), 0, 14)
        face = rect
        bg_c = bg
    pygame.draw.rect(board_surf, bg_c, face, 0, 14)
    sheen = pygame.Rect(face.left + 8, face.top + 4, max(1, face.width - 16), max(3, face.height // 3))
    pygame.draw.rect(board_surf, tuple(min(255, c + 24) for c in bg_c), sheen, 0, 10)
    pygame.draw.rect(board_surf, border, face, 3, 14)
    txt = btn_font.render(label, True, text_col)
    board_surf.blit(txt, txt.get_rect(center=face.center))
    menu_buttons[label] = rect


def _present():
    screen.blit(_outer_bg, (0, 0))
    screen.blit(board_surf, (BOARD_OX, BOARD_OY))


def _draw_menu():
    board_surf.fill(COLOR_VIRTUAL)
    main_game.draw_grass(board_surf)
    board_surf.blit(_menu_shade, (0, 0))

    cx = VIRTUAL_WIDTH // 2
    t_sh = title_font.render("SNAKE", True, (255, 255, 255))
    t_fg = title_font.render("SNAKE", True, (216, 62, 48))
    tr = t_fg.get_rect(center=(cx, 92))
    for ox, oy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
        board_surf.blit(t_sh, tr.move(ox, oy))
    board_surf.blit(t_fg, tr)

    # Snake on the left chasing the apple slightly to the right!
    hy = 178
    board_surf.blit(_menu_tail, _menu_tail.get_rect(center=(cx - 122, hy)))
    board_surf.blit(_menu_body, _menu_body.get_rect(center=(cx - 68, hy)))
    board_surf.blit(_menu_head, _menu_head.get_rect(center=(cx - 14, hy)))
    board_surf.blit(_menu_apple, _menu_apple.get_rect(center=(cx + 88, hy)))

    menu_buttons.clear()
    bw, bh = 276, 62
    _draw_meadow_btn("PLAY", pygame.Rect(cx - bw // 2, 240, bw, bh), bg=(96, 168, 42))
    _draw_meadow_btn("SETTINGS", pygame.Rect(cx - bw // 2, 320, bw, bh), bg=(68, 154, 198))
    _draw_meadow_btn("QUIT", pygame.Rect(cx - bw // 2, 400, bw, bh), bg=(224, 82, 66))
    if 'itch' in _social_icons:
        _ir = _social_icons['itch'].get_rect(center=(cx - 52, 506))
        board_surf.blit(_social_icons['itch'], _ir)
        menu_buttons['__ITCH__'] = _ir.inflate(16, 16)
    if 'github' in _social_icons:
        _gr = _social_icons['github'].get_rect(center=(cx + 52, 506))
        board_surf.blit(_social_icons['github'], _gr)
        menu_buttons['__GITHUB__'] = _gr.inflate(16, 16)
    _present()


def _draw_settings():
    board_surf.fill(COLOR_VIRTUAL)
    main_game.draw_grass(board_surf)
    board_surf.blit(_settings_shade, (0, 0))

    cx = VIRTUAL_WIDTH // 2
    card = pygame.Rect(cx - 210, 72, 420, 416)
    pygame.draw.rect(board_surf, (158, 190, 108), card.move(0, 5), 0, 20)
    pygame.draw.rect(board_surf, (248, 253, 232), card, 0, 20)
    pygame.draw.rect(board_surf, (88, 148, 40), card, 4, 20)

    t = btn_font.render("SETTINGS", True, (52, 92, 26))
    board_surf.blit(t, t.get_rect(center=(cx, 128)))

    menu_buttons.clear()
    bw, bh = 330, 64
    _draw_meadow_btn(f"SOUND: {'ON' if settings['sound'] else 'OFF'}", pygame.Rect(cx - bw // 2, 182, bw, bh), bg=(96, 168, 42))
    _draw_meadow_btn(f"SPEED: {settings['speed']}", pygame.Rect(cx - bw // 2, 266, bw, bh), bg=(68, 154, 198))
    _draw_meadow_btn("BACK", pygame.Rect(cx - 120, 382, 240, 60), bg=(224, 82, 66))
    _present()


def _draw_pause():
    board_surf.fill(COLOR_VIRTUAL)
    main_game.draw_elements(board_surf)
    board_surf.blit(_pause_shade, (0, 0))

    cx = VIRTUAL_WIDTH // 2
    t_sh = title_font.render("PAUSED", True, (255, 255, 255))
    t = title_font.render("PAUSED", True, (52, 96, 26))
    tr = t.get_rect(center=(cx, 108))
    board_surf.blit(t_sh, tr.move(3, 3))
    board_surf.blit(t, tr)

    menu_buttons.clear()
    bw, bh = 276, 58
    _draw_meadow_btn("RESUME", pygame.Rect(cx - bw // 2, 186, bw, bh), bg=(96, 168, 42))
    _draw_meadow_btn("SETTINGS", pygame.Rect(cx - bw // 2, 262, bw, bh), bg=(68, 154, 198))
    _draw_meadow_btn("MAIN MENU", pygame.Rect(cx - bw // 2, 338, bw, bh), bg=(244, 250, 224), border=(88, 148, 40), text_col=(52, 92, 26))
    _draw_meadow_btn("QUIT", pygame.Rect(cx - bw // 2, 414, bw, bh), bg=(224, 82, 66))
    _present()


def _draw_play():
    board_surf.fill(COLOR_VIRTUAL)
    main_game.draw_elements(board_surf)
    # Crisp light meadow pause pill
    rect = pygame.Rect(12, 12, 68, 36)
    pygame.draw.rect(board_surf, (246, 252, 232), rect, 0, 12)
    pygame.draw.rect(board_surf, (88, 148, 40), rect, 2, 12)
    lbl = sub_font.render("II", True, (52, 92, 26))
    board_surf.blit(lbl, lbl.get_rect(center=rect.center))
    menu_buttons.clear()
    menu_buttons['PAUSE_PILL'] = rect
    if main_game.is_game_over:
        cx = VIRTUAL_WIDTH // 2
        _draw_meadow_btn("RETRY", pygame.Rect(cx - 128, VIRTUAL_HEIGHT // 2 + 68, 120, 52), bg=(96, 168, 42))
        _draw_meadow_btn("MENU", pygame.Rect(cx + 8, VIRTUAL_HEIGHT // 2 + 68, 120, 52), bg=(68, 154, 198))
    _present()


def _handle_menu_tap(pos):
    global screen_state, settings_return, _was_game_over
    for label, rect in list(menu_buttons.items()):
        if rect.inflate(10, 10).collidepoint(pos):
            _play_sfx('click')
            if screen_state == 'MENU':
                if label == 'PLAY':
                    main_game.restart()
                    _dir_queue.clear()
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
    global touch_start_pos, active_finger_id, screen_state, settings_return, _pressed_pos, _was_game_over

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
                if event.type == pygame.FINGERDOWN and not is_edge_touch(event, bottom_margin=0.05, top_margin=0.02):
                    _pressed_pos = _to_board_pos(event)
                elif event.type == pygame.MOUSEBUTTONDOWN and not getattr(event, 'touch', False):
                    _pressed_pos = _to_board_pos(event)
                elif event.type == pygame.FINGERUP and not is_edge_touch(event, bottom_margin=0.05, top_margin=0.02):
                    _pressed_pos = None
                    if _handle_menu_tap(_to_board_pos(event)) == 'quit':
                        save_settings(settings)
                        lifecycle.shutdown()
                        pygame.quit()
                        sys.exit()
                elif event.type == pygame.MOUSEBUTTONUP and not getattr(event, 'touch', False):
                    _pressed_pos = None
                    if _handle_menu_tap(_to_board_pos(event)) == 'quit':
                        save_settings(settings)
                        lifecycle.shutdown()
                        pygame.quit()
                        sys.exit()
                continue

            if event.type == SCREEN_UPDATE and not lifecycle.paused:
                if _dir_queue:
                    main_game.snake.direction = _dir_queue.popleft()
                main_game.update()
                if main_game.is_game_over and not _was_game_over:
                    _was_game_over = True
                    _play_sfx('gameover')
                elif not main_game.is_game_over:
                    _was_game_over = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP: _queue_direction(Vector2(0, -1))
                elif event.key == pygame.K_DOWN: _queue_direction(Vector2(0, 1))
                elif event.key == pygame.K_LEFT: _queue_direction(Vector2(-1, 0))
                elif event.key == pygame.K_RIGHT: _queue_direction(Vector2(1, 0))

            elif event.type == pygame.FINGERDOWN:
                if is_edge_touch(event, bottom_margin=0.09, top_margin=0.03):
                    ignored_fingers.add(event.finger_id)
                    continue
                bx, by = _to_board_pos(event)
                _pressed_pos = (bx, by)

                if menu_buttons.get('PAUSE_PILL') and menu_buttons['PAUSE_PILL'].inflate(18, 18).collidepoint(bx, by):
                    _play_sfx('click')
                    screen_state = 'PAUSED'
                    set_game_timer(False)
                    _pressed_pos = None
                    ignored_fingers.add(event.finger_id)
                    continue

                if main_game.is_game_over:
                    if menu_buttons.get('RETRY') and menu_buttons['RETRY'].inflate(10, 10).collidepoint(bx, by):
                        _play_sfx('click')
                        main_game.restart()
                        _dir_queue.clear()
                        _was_game_over = False
                    elif menu_buttons.get('MENU') and menu_buttons['MENU'].inflate(10, 10).collidepoint(bx, by):
                        _play_sfx('click')
                        set_game_timer(False)
                        screen_state = 'MENU'
                    _pressed_pos = None
                    ignored_fingers.add(event.finger_id)
                    continue

                if active_finger_id is None:
                    active_finger_id = event.finger_id
                    touch_start_pos = Vector2(bx, by)

            elif event.type == pygame.FINGERMOTION:
                if event.finger_id in ignored_fingers:
                    continue
                if event.finger_id == active_finger_id and touch_start_pos is not None:
                    bx, by = _to_board_pos(event)
                    cur = Vector2(bx, by)
                    delta = cur - touch_start_pos
                    if delta.length() >= SWIPE_THRESHOLD:
                        if abs(delta.x) > abs(delta.y):
                            _queue_direction(Vector2(1, 0) if delta.x > 0 else Vector2(-1, 0))
                        else:
                            _queue_direction(Vector2(0, 1) if delta.y > 0 else Vector2(0, -1))
                        touch_start_pos = cur

            elif event.type == pygame.FINGERUP:
                _pressed_pos = None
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
