# main.py
"""
IMPROVEMENTS TO BE MADE:

1. [FIXED] Don't process inputs faster than the movement of the snake, since that would cause the snake to collide with itself, at the very start of the game, if done fast enough ! (which shouldn't be technically possible)
"""

import sys
import pygame
from pygame.math import Vector2

from settings import (
    FRAMERATE, VIRTUAL_WIDTH, VIRTUAL_HEIGHT, SWIPE_THRESHOLD,
    COLOR_BG, COLOR_VIRTUAL, resource_path
)
from game import MAIN
from android_lifecycle import LifecycleManager, is_back_event, is_edge_touch

# Initialize Pygame
pygame.init()

# Use SCALED | FULLSCREEN so Android runs edge-to-edge on GPU with no per-frame CPU smoothscale
screen = pygame.display.set_mode((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SCALED | pygame.FULLSCREEN)
current_window_width, current_window_height = screen.get_size()

clock = pygame.time.Clock()
icon_img = pygame.image.load(resource_path('Graphics/icon.png')).convert_alpha()
pygame.display.set_icon(icon_img)

SCREEN_UPDATE = pygame.USEREVENT
pygame.time.set_timer(SCREEN_UPDATE, 150)

main_game = MAIN()

touch_start_pos = None
active_finger_id = None
ignored_fingers = set()
input_handled = False


def _on_pause():
    global touch_start_pos, active_finger_id
    touch_start_pos = None
    active_finger_id = None
    ignored_fingers.clear()
    # Freeze snake timer while paused
    pygame.time.set_timer(SCREEN_UPDATE, 0)


def _on_resume():
    pygame.time.set_timer(SCREEN_UPDATE, 150)


lifecycle = LifecycleManager(
    has_audio=True,
    on_pause=_on_pause,
    on_resume=_on_resume,
)


def _draw_frame():
    screen.fill(COLOR_VIRTUAL)
    main_game.draw_elements(screen)


def run():
    global touch_start_pos, active_finger_id, input_handled

    while True:
        res = lifecycle.wait_if_paused(screen, clock, redraw_fn=_draw_frame)
        if res == 'quit':
            break

        for event in pygame.event.get():
            if lifecycle.handle_event(event):
                continue

            if event.type == pygame.QUIT or is_back_event(event):
                lifecycle.shutdown()
                pygame.quit()
                sys.exit()

            if event.type == SCREEN_UPDATE and not lifecycle.paused:
                main_game.update()
                input_handled = False

            elif event.type == pygame.VIDEORESIZE:
                pass

            elif event.type == pygame.FINGERDOWN:
                # Ignore touches starting in the Android bottom navigation-bar gesture zone
                # or top status-bar edge so revealing the nav bar never steers or restarts.
                if is_edge_touch(event, bottom_margin=0.14, top_margin=0.04):
                    ignored_fingers.add(event.finger_id)
                    continue

                if active_finger_id is None:
                    active_finger_id = event.finger_id
                    if main_game.is_game_over:
                        main_game.restart()
                        touch_start_pos = None
                    else:
                        raw_x = event.x * current_window_width
                        raw_y = event.y * current_window_height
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

        _draw_frame()
        pygame.display.flip()
        clock.tick(FRAMERATE)

    lifecycle.shutdown()
    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    run()
