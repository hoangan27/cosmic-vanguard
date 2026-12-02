import pygame
import random
from src.settings import HEIGHT
from src.systems.utils import load_image_auto_crop

class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        types = ["HEAL", "RAPID_FIRE", "WEAPON_NORMAL", "WEAPON_SPREAD", "WEAPON_LASER"]
        self.type = random.choice(types)

        if self.type == "HEAL":
            img = load_image_auto_crop("assets/images/powerup_heal.png", (30, 30))
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((0, 255, 0))
        elif self.type == "RAPID_FIRE":
            img = load_image_auto_crop("assets/images/powerup_rapid.png", (30, 30))
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((255, 255, 0))
        elif self.type == "WEAPON_NORMAL":
            img = load_image_auto_crop("assets/images/powerup_wnormal.png", (30, 30))
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((0, 150, 255))
        elif self.type == "WEAPON_SPREAD":
            img = load_image_auto_crop("assets/images/powerup_wspread.png", (30, 30))
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((255, 150, 50))
        else: # WEAPON_LASER
            img = load_image_auto_crop("assets/images/powerup_wlaser.png", (30, 30))
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((150, 0, 150))

        self.image = img
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 2
        self.pulse_timer = 0

    def update(self):
        self.rect.y += self.speed
        self.pulse_timer += 1
        if self.pulse_timer % 20 < 10:
            self.image.set_alpha(255)
        else:
            self.image.set_alpha(200)

        if self.rect.top > HEIGHT:
            self.kill()