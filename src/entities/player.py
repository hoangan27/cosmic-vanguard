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
        
        # --- Cơ chế Overheat ---
        self.heat = 0.0
        self.max_heat = 100.0
        self.is_overheated = False
        self.overheat_threshold = 30.0
        
        # --- Vũ khí vĩnh viễn ---
        self.weapon_type = "NORMAL" # NORMAL, SPREAD, LASER
        self.weapon_level = 1

    def level_up(self):
        self.level += 1
        self.max_hp += 20
        self.hp = self.max_hp
        self.damage += 2
        self.speed += 0.2
        self.max_heat += 20

    def take_damage(self, dmg):
        if self.invincible_timer > 0:
            return
        self.hp -= dmg
        self.invincible_timer = 60

    def update(self, dx, dy, angle, is_shooting, bullets_group):
        self.rect.x += dx * self.speed
        self.rect.y += dy * self.speed
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

        self.angle = angle
        self.image = pygame.transform.rotate(self.original_image, -math.degrees(self.angle) - 90)
        self.rect = self.image.get_rect(center=self.rect.center)

        if self.invincible_timer > 0:
            self.invincible_timer -= 1
            if (self.invincible_timer // 5) % 2 == 0:
                self.image.set_alpha(80)
            else:
                self.image.set_alpha(255)
        else:
            self.image.set_alpha(255)

        if self.shoot_cooldown > 0: self.shoot_cooldown -= 1
        if self.rapid_fire_timer > 0: self.rapid_fire_timer -= 1

        if self.rapid_fire_timer > 0:
            self.heat = 0
            self.is_overheated = False
        elif self.is_overheated:
            self.heat -= 0.5
            if self.heat <= self.overheat_threshold:
                self.heat = self.overheat_threshold
                self.is_overheated = False
        elif not is_shooting:
            self.heat -= 0.25
            if self.heat < 0:
                self.heat = 0

        can_shoot = not self.is_overheated or self.rapid_fire_timer > 0
        if is_shooting and self.shoot_cooldown <= 0 and can_shoot:
            self.shoot(bullets_group)

    def shoot(self, bullets_group):
        if self.weapon_type == "NORMAL":
            if self.weapon_level == 1:
                angles, offsets = [self.angle], [0]
            elif self.weapon_level == 2:
                angles, offsets = [self.angle, self.angle], [-12, 12]
            else:
                angles, offsets = [self.angle, self.angle, self.angle], [-18, 0, 18]
                
            perp_angle = self.angle + math.pi/2
            for a, off in zip(angles, offsets):
                bx = self.rect.centerx + math.cos(self.angle) * 25 + math.cos(perp_angle) * off
                by = self.rect.centery + math.sin(self.angle) * 25 + math.sin(perp_angle) * off
                bullets_group.add(Bullet(bx, by, a, self.damage, is_enemy=False, piercing=False))

        elif self.weapon_type == "SPREAD":
            if self.weapon_level == 1:
                angles = [self.angle - 0.25, self.angle, self.angle + 0.25]
            elif self.weapon_level == 2:
                angles = [self.angle - 0.4, self.angle - 0.2, self.angle, self.angle + 0.2, self.angle + 0.4]
            else:
                angles = [self.angle - 0.6, self.angle - 0.4, self.angle - 0.2, self.angle, self.angle + 0.2, self.angle + 0.4, self.angle + 0.6]
                
            for a in angles:
                bx = self.rect.centerx + math.cos(a) * 25
                by = self.rect.centery + math.sin(a) * 25
                bullets_group.add(Bullet(bx, by, a, self.damage, is_enemy=False, piercing=False))

        elif self.weapon_type == "LASER":
            if self.weapon_level == 1:
                angles = [self.angle]
            elif self.weapon_level == 2:
                angles = [self.angle - 0.15, self.angle + 0.15]
            else:
                angles = [self.angle - 0.3, self.angle, self.angle + 0.3]
                
            for a in angles:
                bx = self.rect.centerx + math.cos(a) * 25
                by = self.rect.centery + math.sin(a) * 25
                bullets_group.add(Bullet(bx, by, a, self.damage, is_enemy=False, piercing=True))

        self.shoot_cooldown = 5 if self.rapid_fire_timer > 0 else 12
        if self.sound_engine:
            self.sound_engine.play_shoot()
            
        if self.rapid_fire_timer <= 0:
            self.heat += 3.0
            if self.heat >= self.max_heat:
                self.heat = self.max_heat
                self.is_overheated = True