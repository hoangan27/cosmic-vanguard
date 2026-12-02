import pygame
import math
from src.settings import WIDTH, HEIGHT
from src.entities.bullet import Bullet
from src.systems.utils import load_image_auto_crop

class Player(pygame.sprite.Sprite):
    def __init__(self, sound_engine=None):
        super().__init__()
        self.sound_engine = sound_engine

        img = load_image_auto_crop("assets/images/player.png", (40, 40))
        if img is None:
            img = pygame.Surface((35, 35), pygame.SRCALPHA)
            pygame.draw.polygon(img, (0, 150, 255), [(17, 0), (0, 35), (35, 35)])

        self.original_image = img
        self.image = self.original_image.copy()
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT - 100))

        self.level = 1
        self.max_hp = 100
        self.hp = self.max_hp
        self.damage = 10
        self.speed = 5
        self.angle = 0
        self.shoot_cooldown = 0
        self.rapid_fire_timer = 0
        self.invincible_timer = 0

    def level_up(self):
        self.level += 1
        self.max_hp += 20
        self.hp = self.max_hp
        self.damage += 2
        self.speed += 0.2

    def take_damage(self, dmg):
        if self.invincible_timer > 0:
            return
        self.hp -= dmg
        self.invincible_timer = 60

    def update(self, dx, dy, angle, is_shooting, bullets_group):
        # Di chuyển
        self.rect.x += dx * self.speed
        self.rect.y += dy * self.speed
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

        # Xoay theo chuột
        self.angle = angle
        self.image = pygame.transform.rotate(
            self.original_image, -math.degrees(self.angle) - 90)
        self.rect = self.image.get_rect(center=self.rect.center)

        # Nhấp nháy khi bất tử
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            if (self.invincible_timer // 5) % 2 == 0:
                self.image.set_alpha(80)
            else:
                self.image.set_alpha(255)
        else:
            self.image.set_alpha(255)

        # Hồi chiêu
        if self.shoot_cooldown > 0: self.shoot_cooldown -= 1
        if self.rapid_fire_timer > 0: self.rapid_fire_timer -= 1

        # Bắn
        if is_shooting and self.shoot_cooldown <= 0:
            self.shoot(bullets_group)

    def shoot(self, bullets_group):
        bx = self.rect.centerx + math.cos(self.angle) * 25
        by = self.rect.centery + math.sin(self.angle) * 25
        bullets_group.add(Bullet(bx, by, self.angle, self.damage, is_enemy=False))
        self.shoot_cooldown = 5 if self.rapid_fire_timer > 0 else 12
        if self.sound_engine:
            self.sound_engine.play_shoot()