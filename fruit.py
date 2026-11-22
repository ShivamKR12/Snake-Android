import random
import pygame
from pygame.math import Vector2
from settings import CELL_SIZE, CELL_NUMBER, resource_path

class FRUIT:
    def __init__(self):
        self.image = pygame.image.load(resource_path('Graphics/apple.png')).convert_alpha()
        self.randomize()
    
    def draw_fruit(self, surface):
        fruit_rect = pygame.Rect(int(self.position.x * CELL_SIZE), int(self.position.y * CELL_SIZE), CELL_SIZE, CELL_SIZE)
        surface.blit(self.image, fruit_rect)
    
    def randomize(self):
        self.x = random.randint(0, CELL_NUMBER - 1)
        self.y = random.randint(0, CELL_NUMBER - 1)
        self.position = Vector2(self.x, self.y)
