import pygame
from src.settings import WHITE, RED, GREEN, YELLOW, WIDTH
from src.entities.boss import Boss

class HUD:
    def __init__(self):
        self.font = pygame.font.SysFont("Arial", 18, bold=True)
        self.boss_font = pygame.font.SysFont("Arial", 14, bold=True)

    def draw(self, screen, player, score, phase, enemies=None, high_score=0):
        score_text = self.font.render(f"SCORE: {score}  |  HIGH SCORE: {high_score}  |  PHASE: {phase}", True, WHITE)
        screen.blit(score_text, (15, 15))

        bar_w, bar_h = 150, 20
        bar_x, bar_y = 15, 45
        pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_w, bar_h))
        hp_ratio = max(0, player.hp / player.max_hp)
        pygame.draw.rect(screen, GREEN, (bar_x, bar_y, int(bar_w * hp_ratio), bar_h))
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 2)

        hp_text = self.font.render(f"LV.{player.level} HP: {int(player.hp)}", True, WHITE)
        screen.blit(hp_text, (bar_x + bar_w + 10, bar_y))

        # Hiển thị loại vũ khí và cấp độ hiện tại (Lv.1 -> Lv.3)
        if hasattr(player, 'weapon_type') and player.weapon_type != "normal":
            weapon_name = player.weapon_type.replace("WEAPON_", "")
            gun_text = self.font.render(f"GUN: {weapon_name} (LV.{player.weapon_level})", True, YELLOW)
            screen.blit(gun_text, (WIDTH - 210, 15))

        if hasattr(player, 'rapid_fire_timer') and player.rapid_fire_timer > 0:
            buff_text = self.font.render("RAPID FIRE", True, YELLOW)
            screen.blit(buff_text, (WIDTH - 210, 40))
            buff_ratio = player.rapid_fire_timer / 300
            pygame.draw.rect(screen, YELLOW, (WIDTH - 210, 62, int(140 * buff_ratio), 8))

        if enemies is not None:
            for enemy in enemies:
                if isinstance(enemy, Boss):
                    b_w, b_h = 200, 12
                    b_x = enemy.rect.centerx - (b_w // 2)
                    b_y = enemy.rect.top - 25
                    pygame.draw.rect(screen, RED, (b_x, b_y, b_w, b_h))
                    ratio = max(0, enemy.hp / enemy.max_hp)
                    pygame.draw.rect(screen, YELLOW, (b_x, b_y, int(b_w * ratio), b_h))
                    pygame.draw.rect(screen, WHITE, (b_x, b_y, b_w, b_h), 1)
                    b_text = self.boss_font.render(f"BOSS (PHASE {phase})", True, WHITE)
                    screen.blit(b_text, (enemy.rect.centerx - b_text.get_width() // 2,
                                         b_y - 16))
                    break

    def draw_wave_status(self, screen, wave_number, player):
        wave_text = self.font.render(f"WAVE: {wave_number}", True, WHITE)
        screen.blit(wave_text, (15, 75))
        self.draw_active_skill(screen, player)

    def draw_active_skill(self, screen, player):
        if not player.active_skill:
            return
        remaining = (player.active_skill_cooldown + 59) // 60
        text = (
            f"E: {player.active_skill} READY"
            if player.active_skill_cooldown <= 0
            else f"E: {player.active_skill} {remaining}s"
        )
        skill_text = self.font.render(text, True, YELLOW)
        screen.blit(skill_text, (15, 100))