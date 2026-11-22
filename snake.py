import pygame
from pygame.math import Vector2
from settings import CELL_SIZE, resource_path

class SNAKE:
    def __init__(self):
        self.body = [Vector2(5, 10), Vector2(4, 10), Vector2(3, 10)]
        self.direction = Vector2(0, 0)
        self.new_block = False

        self.head_up = pygame.image.load(resource_path('Graphics/head_up.png')).convert_alpha()
        self.head_down = pygame.image.load(resource_path('Graphics/head_down.png')).convert_alpha()
        self.head_right = pygame.image.load(resource_path('Graphics/head_right.png')).convert_alpha()
        self.head_left = pygame.image.load(resource_path('Graphics/head_left.png')).convert_alpha()

        self.tail_up = pygame.image.load(resource_path('Graphics/tail_up.png')).convert_alpha()
        self.tail_down = pygame.image.load(resource_path('Graphics/tail_down.png')).convert_alpha()
        self.tail_right = pygame.image.load(resource_path('Graphics/tail_right.png')).convert_alpha()
        self.tail_left = pygame.image.load(resource_path('Graphics/tail_left.png')).convert_alpha()

        self.body_vertical = pygame.image.load(resource_path('Graphics/body_vertical.png')).convert_alpha()
        self.body_horizontal = pygame.image.load(resource_path('Graphics/body_horizontal.png')).convert_alpha()

        self.body_tr = pygame.image.load(resource_path('Graphics/body_tr.png')).convert_alpha()
        self.body_tl = pygame.image.load(resource_path('Graphics/body_tl.png')).convert_alpha()
        self.body_br = pygame.image.load(resource_path('Graphics/body_br.png')).convert_alpha()
        self.body_bl = pygame.image.load(resource_path('Graphics/body_bl.png')).convert_alpha()

        self.crunch_sound = pygame.mixer.Sound(resource_path('Sound/crunch.wav'))
    
    def draw_snake(self, surface):
        self.update_head_graphics()
        self.update_tail_graphics()

        for index, block in enumerate(self.body):
            x_position = int(block.x * CELL_SIZE)
            y_position = int(block.y * CELL_SIZE)
            block_rect = pygame.Rect(x_position, y_position, CELL_SIZE, CELL_SIZE)
            
            if index == 0:
                surface.blit(self.head, block_rect)
            elif index == len(self.body) - 1:
                surface.blit(self.tail, block_rect)
            else:
                previous_block = self.body[index + 1] - block
                next_block = self.body[index - 1] - block
                if previous_block.x == next_block.x:
                    surface.blit(self.body_vertical, block_rect)
                elif previous_block.y == next_block.y:
                    surface.blit(self.body_horizontal, block_rect)
                else:
                    if previous_block.x == -1 and next_block.y == -1 or previous_block.y == -1 and next_block.x == -1:
                        surface.blit(self.body_tl, block_rect)
                    elif previous_block.x == -1 and next_block.y == 1 or previous_block.y == 1 and next_block.x == -1:
                        surface.blit(self.body_bl, block_rect)
                    elif previous_block.x == 1 and next_block.y == -1 or previous_block.y == -1 and next_block.x == 1:
                        surface.blit(self.body_tr, block_rect)
                    elif previous_block.x == 1 and next_block.y == 1 or previous_block.y == 1 and next_block.x == 1:
                        surface.blit(self.body_br, block_rect)
    
    def move_snake(self):
        if self.new_block:
            body_copy = self.body[:]
            body_copy.insert(0, body_copy[0] + self.direction)
            self.body = body_copy[:]
            self.new_block = False
        else:
            body_copy = self.body[:-1]
            body_copy.insert(0, body_copy[0] + self.direction)
            self.body = body_copy[:]
    
    def add_block(self):
        self.new_block = True
    
    def update_head_graphics(self):
        head_relation = self.body[1] - self.body[0]
        if head_relation == Vector2(1, 0):
            self.head = self.head_left
        elif head_relation == Vector2(-1, 0):
            self.head = self.head_right
        elif head_relation == Vector2(0, 1):
            self.head = self.head_up
        elif head_relation == Vector2(0, -1):
            self.head = self.head_down
    
    def update_tail_graphics(self):
        tail_relation = self.body[-2] - self.body[-1]
        if tail_relation == Vector2(1, 0):
            self.tail = self.tail_left
        elif tail_relation == Vector2(-1, 0):
            self.tail = self.tail_right
        elif tail_relation == Vector2(0, 1):
            self.tail = self.tail_up
        elif tail_relation == Vector2(0, -1):
            self.tail = self.tail_down

    def play_crunch_sound(self):
        self.crunch_sound.play()

    def reset(self):
        self.body = [Vector2(5, 10), Vector2(4, 10), Vector2(3, 10)]
        self.direction = Vector2(0, 0)
