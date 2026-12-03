import pygame
import random
from src.entities.powerup import PowerUp
from src.entities.boss import Boss
from src.systems.effects import Explosion

class CollisionManager:
    def check_all_collisions(self, game_manager):
        # 1. Đạn Player → Quái/Boss
        hits = pygame.sprite.groupcollide(game_manager.player_bullets,
                                          game_manager.enemies, True, False)
        for bullet, enemy_list in hits.items():
            for enemy in enemy_list:
                if enemy not in game_manager.enemies:
                    continue
                enemy.hp -= bullet.damage
                if isinstance(enemy, Boss):
                    enemy.hit_flash_timer = 3

                if enemy.hp <= 0:
                    # Lưu tọa độ TRƯỚC khi kill
                    center = enemy.rect.center
                    enemy.kill()
                    game_manager.run_statistics.record_enemy_defeat(
                        isinstance(enemy, Boss)
                    )
                    game_manager.sound_engine.play_explosion()
                    game_manager.explosions.add(Explosion(center))

                    if isinstance(enemy, Boss):
                        game_manager.score += 500 * game_manager.phase
                        game_manager.next_phase()
                    elif enemy.enemy_type == "BONUS":
                        game_manager.score += enemy.bonus_value
                        game_manager.powerups.add(PowerUp(
                            center[0], center[1], "SCORE"
                        ))
                    else:
                        game_manager.score += 100
                        if random.random() < 0.3:
                            game_manager.powerups.add(PowerUp(center[0], center[1]))

        # 2. Đạn Quái → Player
        hits = pygame.sprite.spritecollide(game_manager.player,
                                           game_manager.enemy_bullets, True)
        for bullet in hits:
            game_manager.player.take_damage(bullet.damage)

        # 3. Quái cận chiến đâm vào Player (kiểm tra an toàn thủ công)
        for enemy in list(game_manager.enemies):
            if not isinstance(enemy, Boss):
                if hasattr(enemy, 'rect') and enemy.rect is not None:
                    if game_manager.player.rect.colliderect(enemy.rect):
                        if enemy.enemy_type == "BONUS":
                            continue
                        enemy_center = enemy.rect.center
                        enemy.kill()
                        game_manager.sound_engine.play_explosion()
                        game_manager.explosions.add(Explosion(enemy_center))
                        game_manager.player.take_damage(20 + (game_manager.phase - 1) * 5)

# 4. Player nhặt PowerUp
        hits = pygame.sprite.spritecollide(game_manager.player,
                                           game_manager.powerups, True)
        for p in hits:
            if p.type == "HEAL":
                game_manager.player.hp = min(game_manager.player.max_hp,
                                             game_manager.player.hp + 30)
            elif p.type == "RAPID_FIRE":
                game_manager.player.rapid_fire_timer = 300
            elif p.type in [
                "WEAPON_DOUBLE", "WEAPON_SPREAD", "WEAPON_LASER",
                "WEAPON_RAPID", "WEAPON_MISSILE",
            ]:
                if game_manager.player.weapon_type == p.type:
                    # Nhặt trùng loại súng -> Tăng cấp (tối đa cấp 3)
                    game_manager.player.weapon_level = min(3, game_manager.player.weapon_level + 1)
                else:
                    # Nhặt súng khác -> Đổi loại súng và đặt lại cấp 1
                    game_manager.player.weapon_type = p.type
                    game_manager.player.weapon_level = 1
            elif p.type == "SCORE":
                game_manager.score += 250
            elif p.type == "BOMB":
                game_manager.enemy_bullets.empty()