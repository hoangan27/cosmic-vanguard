import pygame
import random
from src.settings import HEIGHT
from src.systems.utils import load_image_auto_crop

class PowerUp(pygame.sprite.Sprite):
    TYPES = (
        "HEAL",
        "RAPID_FIRE",
        "WEAPON_DOUBLE",
        "WEAPON_SPREAD",
        "WEAPON_LASER",
        "WEAPON_RAPID",
        "WEAPON_MISSILE",
        "SCORE",
        "BOMB",
    )

    def __init__(self, x, y, powerup_type=None):
        super().__init__()
        self.type = powerup_type or random.choice(self.TYPES)
        if self.type not in self.TYPES:
            raise ValueError(f"Unknown power-up type: {self.type}")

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
        elif self.type == "WEAPON_DOUBLE":
            img = load_image_auto_crop("assets/images/powerup_double.png", (30, 30))
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((0, 150, 255))
        elif self.type == "WEAPON_SPREAD":
            img = load_image_auto_crop("assets/images/powerup_spread.png", (30, 30))
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((255, 165, 0))
        elif self.type == "WEAPON_LASER":
            img = load_image_auto_crop("assets/images/powerup_laser.png", (30, 30))
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((255, 0, 255))
        elif self.type == "WEAPON_RAPID":
            img = load_image_auto_crop(
                "assets/images/powerup_rapid_cannon.png", (30, 30)
            )
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((80, 255, 255))
        elif self.type == "WEAPON_MISSILE":
            img = load_image_auto_crop(
                "assets/images/powerup_missile.png", (30, 30)
            )
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((255, 160, 40))
        elif self.type == "SCORE":
            img = load_image_auto_crop("assets/images/powerup_score.png", (30, 30))
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((255, 220, 40))
        elif self.type == "BOMB":
            img = load_image_auto_crop("assets/images/powerup_bomb.png", (30, 30))
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((255, 80, 80))
        else:
            raise ValueError(f"No visual defined for power-up type: {self.type}")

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