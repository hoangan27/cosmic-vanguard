import pygame
import math
from src.settings import WIDTH, HEIGHT
from src.systems.utils import load_image_auto_crop

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle, damage=10, is_enemy=False, piercing=False):
        super().__init__()
        self.piercing = piercing
        self.hit_enemies = set() # Lưu danh sách quái đã trúng để đạn xuyên phá không trúng 1 con 2 lần

        if is_enemy:
            img = load_image_auto_crop("assets/images/bullet_enemy.png", (12, 24))
            if img is None:
                img = pygame.Surface((12, 24))
                img.fill((255, 50, 50))
            self.speed = 4
        else:
            if piercing: # Đạn Laser
                img = load_image_auto_crop("assets/images/bullet_laser.png", (10, 40))
                if img is None:
                    img = pygame.Surface((10, 40))
                    img.fill((0, 255, 255))
                self.speed = 16
            else: # Đạn thường
                img = load_image_auto_crop("assets/images/bullet_player.png", (10, 20))
                if img is None:
                    img = pygame.Surface((10, 20))
                    img.fill((50, 255, 50))
                self.speed = 12

        self.original_image = img
        self.image = pygame.transform.rotate(self.original_image, -math.degrees(angle) - 90)
        self.rect = self.image.get_rect(center=(x, y))

        self.dx = math.cos(angle) * self.speed
        self.dy = math.sin(angle) * self.speed
        self.damage = damage
        self.is_enemy = is_enemy

    def update(self):
        self.rect.x += self.dx
        self.rect.y += self.dy
        if (self.rect.right < 0 or self.rect.left > WIDTH
                or self.rect.bottom < 0 or self.rect.top > HEIGHT):
            self.kill()