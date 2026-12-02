# src/systems/collision_manager.py
import pygame
import random
from src.entities.powerup import PowerUp


class CollisionManager:
    def check_collisions(self, game):
        # 1. Player bullets vs enemies
        hits = pygame.sprite.groupcollide(game.enemies, game.player_bullets, False, True)
        for enemy, bullets in hits.items():
            enemy.hp -= 10 * len(bullets)
            if enemy.hp <= 0:
                game.score += enemy.score_value
                if random.random() < 0.25:
                    # ✅ 3 loại powerup: HEAL, RAPID_FIRE, SHIELD
                    ptype = random.choice(["HEAL", "RAPID_FIRE", "SHIELD"])
                    p = PowerUp(enemy.rect.centerx, enemy.rect.centery, ptype)
                    game.powerups.add(p)
                    game.all_sprites.add(p)
                enemy.kill()

        # 2. Enemy bullets vs player
        hits = pygame.sprite.spritecollide(game.player, game.enemy_bullets, True)
        if hits:
            game.player.take_damage(10 * len(hits))

        # 3. Enemies vs player
        hits = pygame.sprite.spritecollide(game.player, game.enemies, False)
        for enemy in hits:
            game.player.take_damage(5)
            if enemy.enemy_type == "basic":
                enemy.kill()

        # 4. PowerUp nhặt được
        powerup_hits = pygame.sprite.spritecollide(game.player, game.powerups, True)
        for p in powerup_hits:
            p.apply_effect(game.player)