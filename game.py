import pygame
from pygame.math import Vector2
from settings import (
    CELL_SIZE, CELL_NUMBER, VIRTUAL_WIDTH, VIRTUAL_HEIGHT,
    COLOR_GRASS, COLOR_SCORE_TEXT, COLOR_RED, COLOR_WHITE, resource_path
)
from snake import SNAKE
from fruit import FRUIT

class MAIN:
    def __init__(self):
        self.snake = SNAKE()
        self.fruit = FRUIT()
        self.is_game_over = False
        
        self.game_font = pygame.font.Font(resource_path('Font/PoetsenOne-Regular.ttf'), 28)
        self.game_over_font = pygame.font.Font(resource_path('Font/PoetsenOne-Regular.ttf'), 62)
        self.sub_font = pygame.font.Font(resource_path('Font/PoetsenOne-Regular.ttf'), 26)
        self._go_overlay = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA)
        self._go_overlay.fill((236, 246, 212, 182))

    def update(self):
        # Only update if the game is active AND the snake is moving
        if not self.is_game_over and self.snake.direction != Vector2(0, 0):
            self.snake.move_snake()
            self.check_collision()
            self.check_fail()
    
    def draw_elements(self, surface):
        self.draw_grass(surface)
        self.snake.draw_snake(surface)
        self.fruit.draw_fruit(surface)
        self.draw_score(surface)
        
        # Draw the overlay if the game is over
        if self.is_game_over:
            self.draw_game_over_screen(surface)
    
    def check_collision(self):
        if self.fruit.position == self.snake.body[0]:
            print(f"[COLLISION] Snake ate Fruit at position: {self.fruit.position}")
            self.fruit.randomize()
            
            # Keep re-randomizing until the fruit is completely outside the snake
            while self.fruit.position in self.snake.body:
                print(f"[COLLISION] Fruit spawned inside Snake body at: {self.fruit.position}. Re-randomizing!")
                self.fruit.randomize()
            
            self.snake.add_block()
            self.snake.play_crunch_sound()
        
        for block in self.snake.body[1:]:
            if block == self.fruit.position:
                print(f"[COLLISION] Fruit spawned inside Snake body at: {block}. Re-randomizing!")
                self.fruit.randomize()
    
    def check_fail(self):
        if not 0 <= self.snake.body[0].x < CELL_NUMBER or not 0 <= self.snake.body[0].y < CELL_NUMBER:
            print(f"[GAME OVER] Wall Collision! Snake head was at: {self.snake.body[0]}")
            self.game_over()
        for block in self.snake.body[1:]:
            if block == self.snake.body[0]:
                print(f"[GAME OVER] Self Collision! Snake bit itself at: {block}")
                self.game_over()
    
    def game_over(self):
        self.is_game_over = True 

    def restart(self):
        self.snake.reset()
        self.is_game_over = False
        self.fruit.randomize()
        
    def draw_game_over_screen(self, surface):
        # 1. Blit cached dark semi-transparent overlay
        surface.blit(self._go_overlay, (0, 0))

        # 2. Draw "GAME OVER" text with crisp white outline
        go_sh = self.game_over_font.render("GAME OVER", True, COLOR_WHITE)
        go_surf = self.game_over_font.render("GAME OVER", True, COLOR_RED)
        go_rect = go_surf.get_rect(center=(VIRTUAL_WIDTH / 2, VIRTUAL_HEIGHT / 2 - 40))
        surface.blit(go_sh, go_rect.move(3, 3))
        surface.blit(go_surf, go_rect)

        # 3. Draw "Tap to restart" subtext
        sub_surf = self.sub_font.render("Tap to restart", True, (52, 92, 26))
        sub_rect = sub_surf.get_rect(center=(VIRTUAL_WIDTH / 2, VIRTUAL_HEIGHT / 2 + 34))
        surface.blit(sub_surf, sub_rect)
        
    def draw_grass(self, surface):
        for row in range(CELL_NUMBER):
            if row % 2 == 0:
                for column in range(CELL_NUMBER):
                    if column % 2 == 0:
                        grass_rect = pygame.Rect(column * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                        pygame.draw.rect(surface, COLOR_GRASS, grass_rect)
            else:
                for column in range(CELL_NUMBER):
                    if column % 2 != 0:
                        grass_rect = pygame.Rect(column * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                        pygame.draw.rect(surface, COLOR_GRASS, grass_rect)

    def draw_score(self, surface):
        score_text = str(len(self.snake.body) - 3)
        score_surface = self.game_font.render(score_text, True, COLOR_SCORE_TEXT)
        score_x = int(CELL_SIZE * CELL_NUMBER - 56)
        score_y = int(CELL_SIZE * CELL_NUMBER - 36)
        score_rect = score_surface.get_rect(center=(score_x, score_y))
        apple_rect = self.fruit.image.get_rect(midright=(score_rect.left - 4, score_rect.centery))
        bg_rect = pygame.Rect(apple_rect.left - 6, apple_rect.top - 3, apple_rect.width + score_rect.width + 18, apple_rect.height + 6)
        pygame.draw.rect(surface, COLOR_GRASS, bg_rect, border_radius=8)
        surface.blit(score_surface, score_rect)
        surface.blit(self.fruit.image, apple_rect)
        pygame.draw.rect(surface, COLOR_SCORE_TEXT, bg_rect, 2, border_radius=8)
