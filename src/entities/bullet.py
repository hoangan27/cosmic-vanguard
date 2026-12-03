import pygame
import math
from src.settings import WIDTH, HEIGHT
from src.systems.utils import load_image_auto_crop

class Bullet(pygame.sprite.Sprite):
    _rotated_image_cache = {}

    def __init__(self, x, y, angle, damage=10, is_enemy=False, bullet_type="normal"):
        super().__init__()

        if bullet_type == "heavy":
            img = load_image_auto_crop("assets/images/bullet_heavy.png", (18, 24))
            if img is None:
                img = pygame.Surface((18, 24), pygame.SRCALPHA)
                pygame.draw.circle(img, (255, 170, 45), (9, 12), 8)
                pygame.draw.circle(img, (255, 245, 180), (9, 12), 3)
        elif bullet_type == "rapid":
            img = load_image_auto_crop("assets/images/bullet_rapid.png", (8, 24))
            if img is None:
                img = pygame.Surface((8, 24), pygame.SRCALPHA)
                pygame.draw.rect(img, (80, 255, 255), (1, 1, 6, 22), border_radius=3)
        elif bullet_type == "laser":
            img = load_image_auto_crop("assets/images/bullet_laser.png", (6, 30))
            if img is None:
                img = pygame.Surface((6, 30))
                img.fill((255, 40, 40) if is_enemy else (0, 255, 255))
        elif is_enemy:
            img = load_image_auto_crop("assets/images/bullet_enemy.png", (12, 24))
            if img is None:
                img = pygame.Surface((12, 24))
                img.fill((255, 50, 50))
        else:
            img = load_image_auto_crop("assets/images/bullet_player.png", (10, 20))
            if img is None:
                img = pygame.Surface((10, 20))
                img.fill((50, 255, 50))

        self.original_image = img
        angle_key = round((-math.degrees(angle) - 90) / 4) * 4
        image_key = (bullet_type, is_enemy, angle_key)
        self.image = Bullet._rotated_image_cache.get(image_key)
        if self.image is None:
            self.image = pygame.transform.rotate(img, angle_key)
            Bullet._rotated_image_cache[image_key] = self.image
        self.rect = self.image.get_rect(center=(x, y))

        self.bullet_type = bullet_type
        self.speed = {
            "heavy": 7,
            "rapid": 14,
            "laser": 16 if not is_enemy else 8,
            "normal": 4 if is_enemy else 12,
        }.get(bullet_type, 12)
        if is_enemy and bullet_type == "normal":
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