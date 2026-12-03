import pygame
import math
import random
from src.settings import WIDTH
from src.entities.enemy import Enemy
from src.entities.bullet import Bullet
from src.systems.utils import load_image_auto_crop
from src.systems.boss_ai import BossAI

class Boss(Enemy):
    def __init__(self, player, phase=1):
        super().__init__(player, phase=phase)
        self.hp = 400 + (phase - 1) * 300
        self.max_hp = self.hp
        self.speed = 2 + (phase - 1) * 0.5

        # Kích thước gốc 100x100, dùng auto_crop
        img = load_image_auto_crop("assets/images/boss.png", (100, 100))
        if img is None:
            img = pygame.Surface((100, 100))
            img.fill((150, 0, 150))
        self.image = img
        self.base_image = img.copy()

        self.rect = self.image.get_rect(center=(WIDTH // 2, 150))

        self.skills = ["SPREAD", "RADIAL", "SUMMON", "LASER", "BARRAGE"]
        self.current_skill_index = 0
        self.skill_timer = 180
        self.attack_cooldown = 60
        self.direction = 1
        self.hit_flash_timer = 0
        self.bullet_damage = 20 + (phase - 1) * 5
        self.ai = BossAI()

    def update(self, enemy_bullets_group, enemies_group=None, player_bullets_group=None):
        # Hiệu ứng nháy trắng khi trúng đạn
        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= 1
            if self.image.get_at((0, 0))[3] > 0:  # Kiểm tra có alpha
                self.image.fill((255, 255, 255, 255), special_flags=pygame.BLEND_RGBA_ADD)
        else:
            try:
                self.image = self.base_image.copy()
            except Exception:
                self.image = pygame.Surface((100, 100))
                self.image.fill((150, 0, 150))

        self.rect.x += self.direction * self.speed
        if self.rect.right >= WIDTH or self.rect.left <= 0:
            self.direction *= -1

        # AI quyết định kỹ năng dựa trên trạng thái trận đấu
        self.skill_timer -= 1
        if self.skill_timer <= 0:
            distance = math.hypot(
                self.player.rect.centerx - self.rect.centerx,
                self.player.rect.centery - self.rect.centery,
            )
            minion_count = 0
            if enemies_group is not None:
                minion_count = sum(
                    1 for enemy in enemies_group
                    if not isinstance(enemy, Boss)
                )

            boss_hp_ratio = self.hp / self.max_hp
            player_hp_ratio = self.player.hp / self.player.max_hp
            player_bullet_count = len(player_bullets_group) if player_bullets_group is not None else 0

            chosen_skill = self.ai.choose_skill(
                boss_hp_ratio,
                player_hp_ratio,
                distance,
                minion_count,
                player_bullet_count,
            )
            self.current_skill_index = self.skills.index(chosen_skill)
            self.skill_timer = 180
            self.attack_cooldown = 60

        # Bắn
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
            return

        current_skill = self.skills[self.current_skill_index]
        dx = self.player.rect.centerx - self.rect.centerx
        dy = self.player.rect.centery - self.rect.centery
        base_angle = math.atan2(dy, dx)

        if current_skill == "SPREAD":
            for off in [-0.3, -0.15, 0, 0.15, 0.3]:
                if len(enemy_bullets_group) >= 300:
                    break
                enemy_bullets_group.add(Bullet(self.rect.centerx, self.rect.bottom,
                                               base_angle + off, self.bullet_damage, True))
            self.attack_cooldown = max(30, 60 - (self.phase - 1) * 5)

        elif current_skill == "RADIAL":
            for i in range(12):
                if len(enemy_bullets_group) >= 300:
                    break
                enemy_bullets_group.add(Bullet(self.rect.centerx, self.rect.centery,
                                               i * (2 * math.pi / 12),
                                               self.bullet_damage, True))
            self.attack_cooldown = max(45, 90 - (self.phase - 1) * 5)

        elif current_skill == "SUMMON":
            if enemies_group is not None:
                summon_count = 2 + (self.phase - 1) // 2
                if self.hp < self.max_hp * 0.35:
                    summon_count += 1
                for _ in range(summon_count):
                    minion_type = random.choice(["MELEE", "RANGED"])
                    minion = Enemy(self.player, minion_type, self.phase)
                    minion.rect.centerx = max(20, min(WIDTH - 20,
                                                     self.rect.centerx + random.randint(-100, 100)))
                    minion.rect.centery = self.rect.bottom
                    enemies_group.add(minion)
            self.attack_cooldown = 120

        elif current_skill == "LASER":
            for offset in [-0.12, 0, 0.12]:
                if len(enemy_bullets_group) >= 300:
                    break
                enemy_bullets_group.add(Bullet(
                    self.rect.centerx,
                    self.rect.bottom,
                    base_angle + offset,
                    int(self.bullet_damage * 1.25),
                    True,
                    "laser",
                ))
            self.attack_cooldown = max(35, 55 - (self.phase - 1) * 4)

        elif current_skill == "BARRAGE":
            fan_count = 9 + min(5, self.phase - 1)
            for i in range(fan_count):
                if len(enemy_bullets_group) >= 300:
                    break
                offset = (i - (fan_count - 1) / 2) * 0.09
                enemy_bullets_group.add(Bullet(
                    self.rect.centerx,
                    self.rect.centery,
                    base_angle + offset,
                    int(self.bullet_damage * 0.75),
                    True,
                ))
            self.attack_cooldown = max(25, 40 - (self.phase - 1) * 3)