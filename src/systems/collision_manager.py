import pygame
import random
from src.entities.powerup import PowerUp
from src.entities.boss import Boss
from src.systems.effects import Explosion

class CollisionManager:
    def check_all_collisions(self, game_manager):
        # 1. Đạn Player → Quái/Boss (Hỗ trợ đạn xuyên phá)
        for bullet in list(game_manager.player_bullets):
            if not bullet.alive(): continue
            for enemy in list(game_manager.enemies):
                if not enemy.alive(): continue
                
                if bullet.rect.colliderect(enemy.rect):
                    # Xử lý đạn xuyên phá
                    if bullet.piercing:
                        if enemy in bullet.hit_enemies:
                            continue # Đã trúng con này rồi thì bỏ qua
                        bullet.hit_enemies.add(enemy)
                    else:
                        bullet.kill() # Đạn thường biến mất
                    
                    enemy.hp -= bullet.damage
                    if isinstance(enemy, Boss):
                        enemy.hit_flash_timer = 3

                    if enemy.hp <= 0:
                        center = enemy.rect.center
                        enemy.kill()
                        game_manager.sound_engine.play_explosion()
                        game_manager.explosions.add(Explosion(center))

                        if isinstance(enemy, Boss):
                            game_manager.score += 500 * game_manager.phase
                            game_manager.next_phase()
                        else:
                            game_manager.score += 100
                            if random.random() < 0.3:
                                game_manager.powerups.add(PowerUp(center[0], center[1]))
                    
                    if not bullet.piercing:
                        break # Đạn đã chết, thoát vòng lặp quái

        # 2. Đạn Quái → Player
        hits = pygame.sprite.spritecollide(game_manager.player, game_manager.enemy_bullets, True)
        for bullet in hits:
            game_manager.player.take_damage(bullet.damage)

        # 3. Quái cận chiến đâm vào Player
        for enemy in list(game_manager.enemies):
            if not isinstance(enemy, Boss):
                if hasattr(enemy, 'rect') and enemy.rect is not None:
                    if game_manager.player.rect.colliderect(enemy.rect):
                        enemy_center = enemy.rect.center
                        enemy.kill()
                        game_manager.sound_engine.play_explosion()
                        game_manager.explosions.add(Explosion(enemy_center))
                        game_manager.player.take_damage(20 + (game_manager.phase - 1) * 5)

        # 4. Player nhặt PowerUp
        hits = pygame.sprite.spritecollide(game_manager.player, game_manager.powerups, True)
        for p in hits:
            if p.type == "HEAL":
                game_manager.player.hp = min(game_manager.player.max_hp, game_manager.player.hp + 30)
            elif p.type == "RAPID_FIRE":
                game_manager.player.rapid_fire_timer = 300
            elif p.type.startswith("WEAPON_"):
                new_type = p.type.replace("WEAPON_", "")
                if game_manager.player.weapon_type == new_type:
                    # Nhặt trùng hệ -> Tăng cấp (Max 3)
                    game_manager.player.weapon_level = min(3, game_manager.player.weapon_level + 1)
                else:
                    # Nhặt hệ mới -> Đổi vũ khí, reset cấp 1
                    game_manager.player.weapon_type = new_type
                    game_manager.player.weapon_level = 1