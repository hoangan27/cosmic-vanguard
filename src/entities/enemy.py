# src/entities/enemy.py
import pygame
import math
from src.settings import *
from src.entities.bullet import Bullet


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, player, enemy_bullets, enemy_type="basic"):
        super().__init__()
        self.player = player
        self.enemy_bullets = enemy_bullets
        self.enemy_type = enemy_type

        if enemy_type == "basic":
            self.image = pygame.Surface((30, 30))
            self.image.fill(RED)
            self.hp = 20
            self.speed = 2
            self.score_value = 100

        elif enemy_type == "shooter":
            self.image = pygame.Surface((30, 30))
            self.image.fill((255, 165, 0))
            self.hp = 40
            self.speed = 1.2
            self.score_value = 200
            self.shoot_interval = 1500
            self.last_shot = 0
            self.preferred_distance = 250

        elif enemy_type == "boss":
            self.image = pygame.Surface((80, 80))
            self.image.fill((160, 0, 200))
            self.hp = 400
            self.speed = 0.6
            self.score_value = 1000
            self.shoot_interval = 900
            self.last_shot = 0

        # ✅ Lưu max_hp để tính tỉ lệ thanh máu
        self.max_hp = self.hp

        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)

    def update(self):
        if not self.player or not self.player.alive():
            return

        to_player = self.player.pos - self.pos
        distance = to_player.length()
        if distance == 0:
            return
        direction = to_player / distance

        if self.enemy_type == "basic":
            self.pos += direction * self.speed

        elif self.enemy_type == "shooter":
            if distance > self.preferred_distance + 50:
                self.pos += direction * self.speed
            elif distance < self.preferred_distance - 50:
                self.pos -= direction * self.speed
            self._try_shoot()

        elif self.enemy_type == "boss":
            self.pos += direction * self.speed
            self._try_shoot_spread()

        self.rect.center = self.pos

    def _try_shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot >= self.shoot_interval:
            self.last_shot = now
            direction = (self.player.pos - self.pos).normalize()
            bullet = Bullet(self.rect.centerx, self.rect.centery,
                            direction, is_enemy=True)
            self.enemy_bullets.add(bullet)

    def _try_shoot_spread(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot >= self.shoot_interval:
            self.last_shot = now
            for i in range(8):
                angle = math.radians(i * 45)
                direction = pygame.math.Vector2(math.cos(angle), math.sin(angle))
                bullet = Bullet(self.rect.centerx, self.rect.centery,
                                direction, is_enemy=True)
                self.enemy_bullets.add(bullet)