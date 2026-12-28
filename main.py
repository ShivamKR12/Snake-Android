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

# Initialize Pygame
pygame.init()

# Use SCALED | FULLSCREEN so Android runs edge-to-edge on GPU with no per-frame CPU smoothscale
screen = pygame.display.set_mode((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SCALED | pygame.FULLSCREEN)
current_window_width, current_window_height = screen.get_size()
virtual_surface = screen
scaled_rect = pygame.Rect(0, 0, VIRTUAL_WIDTH, VIRTUAL_HEIGHT)

def recalculate_scale(window_w, window_h):
    """Calculates scaling parameters to fit game cleanly into any resolution layout without stretching."""
    global scaled_rect
    
    scale = min(window_w / VIRTUAL_WIDTH, window_h / VIRTUAL_HEIGHT)
    new_w = int(VIRTUAL_WIDTH * scale)
    new_h = int(VIRTUAL_HEIGHT * scale)
    
    new_x = (window_w - new_w) // 2
    new_y = (window_h - new_h) // 2
    
    scaled_rect = pygame.Rect(new_x, new_y, new_w, new_h)

# Recalculate right away for actual Android resolution boundaries
recalculate_scale(current_window_width, current_window_height)

clock = pygame.time.Clock()
icon_img = pygame.image.load(resource_path('Graphics/icon.png')).convert_alpha()
pygame.display.set_icon(icon_img)

SCREEN_UPDATE = pygame.USEREVENT 
pygame.time.set_timer(SCREEN_UPDATE, 150)

main_game = MAIN()

touch_start_pos = None
input_handled = False

def run():
    global touch_start_pos, input_handled, current_window_width, current_window_height, screen

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_AC_BACK):
                pygame.quit()
                sys.exit() 
                
            if event.type == SCREEN_UPDATE:
                main_game.update()
                input_handled = False

            elif event.type == pygame.VIDEORESIZE:
                pass
                
            elif event.type == pygame.FINGERDOWN:
                if main_game.is_game_over:
                    main_game.restart()
                else:
                    raw_x = event.x * current_window_width
                    raw_y = event.y * current_window_height
                    touch_start_pos = Vector2(raw_x, raw_y)
                
            elif event.type == pygame.FINGERMOTION and touch_start_pos is not None:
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
                touch_start_pos = None

        # Render directly onto the GPU-scaled virtual screen (no per-frame smoothscale!)
        screen.fill(COLOR_VIRTUAL)
        main_game.draw_elements(screen)

        pygame.display.flip()
        clock.tick(FRAMERATE)

if __name__ == '__main__':
    run()
