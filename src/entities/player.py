# src/entities/player.py
import pygame
import math
from src.settings import *
from src.entities.bullet import Bullet


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()

        self.original_image = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.polygon(self.original_image, GREEN, [(20, 0), (0, 40), (40, 40)])

        self.image = self.original_image.copy()
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)

        self.hp = PLAYER_HP
        self.max_hp = PLAYER_HP
        self.speed = PLAYER_SPEED
        self.angle = -90

        self.shoot_cooldown = SHOOT_COOLDOWN
        self.last_shot = 0
        self.rapid_fire_timer = 0

        # ✅ Khiên
        self.shield_timer = 0

        self.last_tick = pygame.time.get_ticks()
        self.last_damage_time = 0
        self.damage_cooldown = PLAYER_DAMAGE_COOLDOWN

    def update(self):
        keys = pygame.key.get_pressed()
        move = pygame.math.Vector2(0, 0)
        if keys[pygame.K_w]: move.y -= 1
        if keys[pygame.K_s]: move.y += 1
        if keys[pygame.K_a]: move.x -= 1
        if keys[pygame.K_d]: move.x += 1

        if move.length() > 0:
            move = move.normalize() * self.speed
            self.pos += move
            self.pos.x = max(20, min(WIDTH - 20, self.pos.x))
            self.pos.y = max(20, min(HEIGHT - 20, self.pos.y))

        mouse_x, mouse_y = pygame.mouse.get_pos()
        self.angle = math.degrees(
            math.atan2(mouse_y - self.pos.y, mouse_x - self.pos.x)
        )

        self.image = pygame.transform.rotate(self.original_image, -self.angle - 90)
        self.rect = self.image.get_rect(center=self.pos)

        now = pygame.time.get_ticks()
        dt = now - self.last_tick
        self.last_tick = now
        if self.rapid_fire_timer > 0:
            self.rapid_fire_timer = max(0, self.rapid_fire_timer - dt)
        if self.shield_timer > 0:
            self.shield_timer = max(0, self.shield_timer - dt)

    def shoot(self, bullets_group):
        now = pygame.time.get_ticks()
        cooldown = RAPID_FIRE_COOLDOWN if self.rapid_fire_timer > 0 else self.shoot_cooldown
        if now - self.last_shot >= cooldown:
            rad = math.radians(self.angle)
            direction = pygame.math.Vector2(math.cos(rad), math.sin(rad))
            bullet = Bullet(self.rect.centerx, self.rect.centery, direction)
            bullets_group.add(bullet)
            self.last_shot = now

    def take_damage(self, amount):
        # ✅ Nếu đang có khiên → không nhận sát thương
        if self.shield_timer > 0:
            return

        now = pygame.time.get_ticks()
        if now - self.last_damage_time >= self.damage_cooldown:
            self.hp -= amount
            self.last_damage_time = now