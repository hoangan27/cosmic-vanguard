# src/entities/powerup.py
import pygame
from src.settings import *


class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x, y, type):
        super().__init__()
        self.type = type
        self.image = pygame.Surface((20, 20))

        if type == "HEAL":
            self.image.fill(GREEN)
        elif type == "RAPID_FIRE":
            self.image.fill(BLUE)
        elif type == "SHIELD":
            self.image.fill((255, 255, 0))   # vàng

        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)
        self.speed = 1.5

    def update(self):
        self.pos.y += self.speed
        self.rect.center = self.pos
        if self.rect.top > HEIGHT:
            self.kill()

    def apply_effect(self, player):
        if self.type == "HEAL":
            player.hp = min(player.hp + 20, PLAYER_HP)
        elif self.type == "RAPID_FIRE":
            player.rapid_fire_timer = 5000
        elif self.type == "SHIELD":
            player.shield_timer = 6000   # 6 giây bất tử