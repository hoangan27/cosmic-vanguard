import pygame
import math
import random
from src.settings import WIDTH
from src.entities.bullet import Bullet
from src.systems.utils import load_image_auto_crop

class Enemy(pygame.sprite.Sprite):
    def __init__(self, player, enemy_type="MELEE", phase=1):
        super().__init__()
        self.player = player
        self.enemy_type = enemy_type
        self.phase = phase
        self.bonus_value = 250 if enemy_type == "BONUS" else 0

        if self.enemy_type == "MELEE":
            # Kích thước gốc 30x30
            img = load_image_auto_crop("assets/images/enemy_melee.png", (30, 30))
            if img is None:
                img = pygame.Surface((30, 30))
                img.fill((255, 50, 50))
            self.image = img
            self.hp = 30 + (phase - 1) * 15
            self.speed = 2.5 + (phase - 1) * 0.3
        else:
            # Kích thước gốc 25x25
            img = load_image_auto_crop("assets/images/enemy_ranged.png", (25, 25))
            if img is None:
                img = pygame.Surface((25, 25))
                img.fill((255, 150, 50))
            self.image = img
            self.hp = 15 + (phase - 1) * 10
            self.speed = 1.5 + (phase - 1) * 0.2

        # ===== BẮT BUỘC PHẢI CÓ CÁC DÒNG NÀY =====
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, WIDTH - self.rect.width)
        self.rect.y = random.randint(-200, -50)
        self.shoot_cooldown = random.randint(60, 120)
        # ==========================================

    def update(self, enemy_bullets_group, enemies_group=None, player_behavior=None):
        if self.enemy_type == "BONUS":
            self.rect.x += self.speed * getattr(self, "formation_direction", 1)
            if self.rect.right < 0 or self.rect.left > WIDTH:
                self.kill()
            return

        target_x, target_y = self.player.rect.center
        if player_behavior and player_behavior.has_observations:
            target_x, target_y = player_behavior.predicted_position(
                self.player,
                12 if self.enemy_type == "MELEE" else 18,
            )

        dx = target_x - self.rect.centerx
        dy = target_y - self.rect.centery
        distance = math.hypot(dx, dy)
        angle = math.atan2(dy, dx)

        if self.enemy_type == "MELEE":
            self.rect.x += math.cos(angle) * self.speed
            self.rect.y += math.sin(angle) * self.speed
        else:  # RANGED
            player_is_aggressive = (
                player_behavior
                and player_behavior.has_observations
                and player_behavior.shooting_ratio >= 0.5
            )
            approach_distance = 450 if player_is_aggressive else 350
            retreat_distance = 350 if player_is_aggressive else 250
            if distance > approach_distance:
                self.rect.x += math.cos(angle) * self.speed
                self.rect.y += math.sin(angle) * self.speed
            elif distance < retreat_distance:
                self.rect.x -= math.cos(angle) * self.speed
                self.rect.y -= math.sin(angle) * self.speed

            if self.shoot_cooldown > 0:
                self.shoot_cooldown -= 1
            else:
                dmg = 15 + (self.phase - 1) * 5
                if len(enemy_bullets_group) < 300:
                    enemy_bullets_group.add(Bullet(self.rect.centerx, self.rect.centery,
                                                   angle, dmg, is_enemy=True))
                self.shoot_cooldown = max(30, random.randint(90, 150) - (self.phase - 1) * 10)