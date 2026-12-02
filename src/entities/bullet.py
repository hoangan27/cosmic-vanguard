import pygame
import math
from src.settings import WIDTH, HEIGHT
from src.systems.utils import load_image_auto_crop

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle, damage=10, is_enemy=False):
        super().__init__()

        # Load ảnh đạn (đạn ta và đạn địch khác nhau)
        if is_enemy:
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
        # Xoay ảnh đạn theo góc bắn (giống Player)
        # Trừ 90 độ vì ảnh gốc thường hướng lên trên (12 giờ)
        self.image = pygame.transform.rotate(self.original_image, -math.degrees(angle) - 90)
        self.rect = self.image.get_rect(center=(x, y))

        self.speed = 4 if is_enemy else 12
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