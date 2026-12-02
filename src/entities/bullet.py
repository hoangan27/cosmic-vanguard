import pygame
import math
from src.settings import WIDTH, HEIGHT
from src.systems.utils import load_image_auto_crop

class Bullet(pygame.sprite.Sprite):
    _rotated_image_cache = {}

    def __init__(self, x, y, angle, damage=10, is_enemy=False, bullet_type="normal"):
        super().__init__()

        if is_enemy:
            img = load_image_auto_crop("assets/images/bullet_enemy.png", (12, 24))
            if img is None:
                img = pygame.Surface((12, 24))
                img.fill((255, 50, 50))
        else:
            if bullet_type == "laser":
                img = load_image_auto_crop("assets/images/bullet_laser.png", (6, 30))
                if img is None:
                    img = pygame.Surface((6, 30))
                    img.fill((0, 255, 255))
            else:
                img = load_image_auto_crop("assets/images/bullet_player.png", (10, 20))
                if img is None:
                    img = pygame.Surface((10, 20))
                    img.fill((50, 255, 50))

        self.original_image = img
        angle_key = round((-math.degrees(angle) - 90) / 4) * 4
        image_key = (id(img), angle_key)
        self.image = Bullet._rotated_image_cache.get(image_key)
        if self.image is None:
            self.image = pygame.transform.rotate(img, angle_key)
            Bullet._rotated_image_cache[image_key] = self.image
        self.rect = self.image.get_rect(center=(x, y))

        self.speed = 16 if bullet_type == "laser" else 12
        if is_enemy:
            self.speed = 4

        self.dx = math.cos(angle) * self.speed
        self.dy = math.sin(angle) * self.speed
        self.damage = damage
        self.is_enemy = is_enemy

    def update(self):
        self.rect.x += self.dx
        self.rect.y += self.dy
        # Giải phóng ngay lập tức khi bay ra ngoài màn hình để không tốn tài nguyên
        if (self.rect.right < -50 or self.rect.left > WIDTH + 50
                or self.rect.bottom < -50 or self.rect.top > HEIGHT + 50):
            self.kill()