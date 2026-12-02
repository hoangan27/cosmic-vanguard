import pygame
import random
from src.settings import HEIGHT
from src.systems.utils import load_image_auto_crop

class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.type = random.choice(["HEAL", "RAPID_FIRE"])

        # Load ảnh theo loại vật phẩm
        if self.type == "HEAL":
            img = load_image_auto_crop("assets/images/powerup_heal.png", (30, 30))
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((0, 255, 0))  # Xanh lá
        else:  # RAPID_FIRE
            img = load_image_auto_crop("assets/images/powerup_rapid.png", (30, 30))
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((255, 255, 0))  # Vàng

        self.image = img
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 2

        # Hiệu ứng nhấp nháy nhẹ để dễ nhìn
        self.pulse_timer = 0

    def update(self):
        # Rớt xuống
        self.rect.y += self.speed
        
        # Nhấp nháy nhẹ (tạo cảm giác lấp lánh)
        self.pulse_timer += 1
        if self.pulse_timer % 20 < 10:
            self.image.set_alpha(255)
        else:
            self.image.set_alpha(200)

        if self.rect.top > HEIGHT:
            self.kill()