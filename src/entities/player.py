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
        self.shield_timer = 0
        self.drone_active = False
        
        self.weapon_type = "normal"
        self.weapon_level = 1
        self.active_skill = None
        self.active_skill_cooldown = 0
        self.invincible_timer = 0

    def level_up(self):
        self.level += 1
        self.max_hp += 20
        self.hp = self.max_hp
        self.damage += 2
        self.speed += 0.2

    def take_damage(self, dmg):
        if self.shield_timer > 0:
            return
        if self.invincible_timer > 0:
            return
        self.hp -= dmg
        self.invincible_timer = 60

    def update(self, dx, dy, angle, is_shooting, bullets_group):
        self.rect.x += dx * self.speed
        self.rect.y += dy * self.speed
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

        self.angle = angle
        
        base_img = self.original_image.copy()
        if self.shield_timer > 0:
            self.shield_timer -= 1
            pygame.draw.circle(base_img, (0, 220, 255, 120), (base_img.get_width()//2, base_img.get_height()//2), 26, 3)

        self.image = pygame.transform.rotate(
            base_img, -math.degrees(self.angle) - 90)
        self.rect = self.image.get_rect(center=self.rect.center)

        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            if (self.invincible_timer // 5) % 2 == 0:
                self.image.set_alpha(80)
            else:
                self.image.set_alpha(255)
        else:
            if self.shield_timer <= 0:
                self.image.set_alpha(255)

        if self.shoot_cooldown > 0: 
            self.shoot_cooldown -= 1
        if self.rapid_fire_timer > 0: 
            self.rapid_fire_timer -= 1
        if self.active_skill_cooldown > 0:
            self.active_skill_cooldown -= 1

        if is_shooting and self.shoot_cooldown <= 0:
            self.shoot(bullets_group)

    def spawn_bullet(self, bullets_group, x, y, angle, damage, bullet_type="normal"):
        if len(bullets_group) < 150:
            bullets_group.add(Bullet(x, y, angle, damage, is_enemy=False, bullet_type=bullet_type))

    def shoot(self, bullets_group):
        # Giới hạn an toàn: giữ tối đa 150 đạn player trên màn hình để chống sụt FPS
        if len(bullets_group) >= 150:
            return

        bx = self.rect.centerx + math.cos(self.angle) * 25
        by = self.rect.centery + math.sin(self.angle) * 25

        cooldown_mult = 0.5 if self.rapid_fire_timer > 0 else 1.0
        lvl_damage_bonus = (self.weapon_level - 1) * 3

        if self.weapon_type == "normal":
            self.spawn_bullet(bullets_group, bx, by, self.angle, self.damage + lvl_damage_bonus)
            self.shoot_cooldown = int(12 * cooldown_mult)

        elif self.weapon_type == "WEAPON_RAPID":
            self.spawn_bullet(
                bullets_group, bx, by, self.angle,
                (self.damage + lvl_damage_bonus) * 0.7,
                bullet_type="rapid",
            )
            self.shoot_cooldown = max(2, int(5 * cooldown_mult))

        elif self.weapon_type == "WEAPON_MISSILE":
            self.spawn_bullet(
                bullets_group, bx, by, self.angle,
                (self.damage + lvl_damage_bonus) * 2.2,
                bullet_type="heavy",
            )
            self.shoot_cooldown = int(24 * cooldown_mult)

        elif self.weapon_type == "WEAPON_DOUBLE":
            bullet_count = self.weapon_level + 1
            spacing = 8  
            start_offset = -(bullet_count - 1) * spacing / 2
            for i in range(bullet_count):
                current_offset = start_offset + i * spacing
                offset_x = math.cos(self.angle + math.pi/2) * current_offset
                offset_y = math.sin(self.angle + math.pi/2) * current_offset
                self.spawn_bullet(bullets_group, bx + offset_x, by + offset_y, self.angle, self.damage + lvl_damage_bonus)
            self.shoot_cooldown = int(10 * cooldown_mult)

        elif self.weapon_type == "WEAPON_SPREAD":
            if self.weapon_level == 1:
                angles = [-0.22, 0, 0.22]
            elif self.weapon_level == 2:
                angles = [-0.32, -0.16, 0, 0.16, 0.32]
            else:
                angles = [-0.42, -0.28, -0.14, 0, 0.14, 0.28, 0.42]

            spread_dmg = self.damage + lvl_damage_bonus
            for angle_offset in angles:
                self.spawn_bullet(bullets_group, bx, by, self.angle + angle_offset, spread_dmg)
            self.shoot_cooldown = int(11 * cooldown_mult)

        elif self.weapon_type == "WEAPON_LASER":
            laser_count = self.weapon_level
            for i in range(laser_count):
                offset_shift = (i - (laser_count - 1) / 2) * 8
                lx = bx + math.cos(self.angle + math.pi/2) * offset_shift
                ly = by + math.sin(self.angle + math.pi/2) * offset_shift
                self.spawn_bullet(bullets_group, lx, ly, self.angle, self.damage * (1.2 + 0.3 * self.weapon_level), bullet_type="laser")
            self.shoot_cooldown = int(10 * cooldown_mult)

        if self.drone_active:
            for side_offset in [-25, 25]:
                dx_drone = math.cos(self.angle + math.pi/2) * side_offset
                dy_drone = math.sin(self.angle + math.pi/2) * side_offset
                self.spawn_bullet(bullets_group, bx + dx_drone, by + dy_drone, self.angle, self.damage * 0.6)

        if self.sound_engine:
            self.sound_engine.play_shoot()

    def activate_skill(self, enemy_bullets_group):
        if self.active_skill is None or self.active_skill_cooldown > 0:
            return False

        if self.active_skill == "BOMB":
            enemy_bullets_group.empty()
        elif self.active_skill == "OVERDRIVE":
            self.rapid_fire_timer = max(self.rapid_fire_timer, 420)
        elif self.active_skill == "SHIELD":
            self.shield_timer = max(self.shield_timer, 480)
        elif self.active_skill == "REPAIR":
            self.hp = min(self.max_hp, self.hp + 50)
        else:
            raise ValueError(f"Unknown active skill: {self.active_skill}")

        self.active_skill_cooldown = 600
        return True