# src/entities/bullet.py
import pygame
from src.settings import *


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, direction, is_enemy=False):
        super().__init__()
        self.is_enemy = is_enemy

        if is_enemy:
            self.image = pygame.Surface((8, 8))
            self.image.fill(RED)
            speed = ENEMY_BULLET_SPEED
        else:
            self.image = pygame.Surface((5, 10))
            self.image.fill(WHITE)
            speed = BULLET_SPEED

        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)
        self.velocity = direction * speed

    def update(self):
        self.pos += self.velocity
        self.rect.center = self.pos
        if (self.rect.bottom < 0 or self.rect.top > HEIGHT or
                self.rect.right < 0 or self.rect.left > WIDTH):
            self.kill()