import pygame
from src.settings import WHITE, RED, GREEN, YELLOW, WIDTH
from src.entities.boss import Boss

class HUD:
    def __init__(self):
        self.font = pygame.font.SysFont("Arial", 18, bold=True)
        self.boss_font = pygame.font.SysFont("Arial", 14, bold=True)
        self.warning_font = pygame.font.SysFont("Arial", 16, bold=True)

    def draw(self, screen, player, score, phase, enemies=None):
        score_text = self.font.render(f"SCORE: {score}  |  PHASE: {phase}", True, WHITE)
        screen.blit(score_text, (15, 15))

        bar_w, bar_h = 150, 20
        bar_x, bar_y = 15, 45
        pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_w, bar_h))
        hp_ratio = max(0, player.hp / player.max_hp)
        pygame.draw.rect(screen, GREEN, (bar_x, bar_y, int(bar_w * hp_ratio), bar_h))
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 2)

        hp_text = self.font.render(f"LV.{player.level} HP: {int(player.hp)}", True, WHITE)
        screen.blit(hp_text, (bar_x + bar_w + 10, bar_y))

        # Thanh Nhiệt
        heat_w, heat_h = 150, 8
        heat_x, heat_y = 15, 75
        pygame.draw.rect(screen, (50, 50, 50), (heat_x, heat_y, heat_w, heat_h))
        
        if player.rapid_fire_timer > 0:
            pygame.draw.rect(screen, (0, 255, 255), (heat_x, heat_y, heat_w, heat_h))
            inf_text = self.warning_font.render("∞", True, WHITE)
            screen.blit(inf_text, (heat_x + heat_w + 10, heat_y - 6))
        else:
            heat_ratio = player.heat / player.max_heat
            heat_color = (0, 255, 0) if heat_ratio < 0.5 else ((255, 255, 0) if heat_ratio < 0.85 else (255, 0, 0))
            pygame.draw.rect(screen, heat_color, (heat_x, heat_y, int(heat_w * heat_ratio), heat_h))
            
            if player.is_overheated:
                if (pygame.time.get_ticks() // 200) % 2 == 0:
                    warn_text = self.warning_font.render("OVERHEATED!", True, RED)
                    screen.blit(warn_text, (heat_x + heat_w + 10, heat_y - 4))
                    
        pygame.draw.rect(screen, WHITE, (heat_x, heat_y, heat_w, heat_h), 1)

        # --- Hiển thị Vũ khí ---
        if player.weapon_type == "NORMAL":
            w_color = (0, 150, 255)
        elif player.weapon_type == "SPREAD":
            w_color = (255, 150, 50)
        else: # LASER
            w_color = (150, 0, 150)
            
        weapon_text = self.font.render(f"WEAPON: {player.weapon_type} (Lv.{player.weapon_level})", True, w_color)
        screen.blit(weapon_text, (15, 90))

        if player.rapid_fire_timer > 0:
            buff_text = self.font.render("RAPID FIRE ACTIVE", True, YELLOW)
            screen.blit(buff_text, (WIDTH - 160, 15))
            buff_ratio = player.rapid_fire_timer / 300
            pygame.draw.rect(screen, YELLOW, (WIDTH - 160, 35, int(140 * buff_ratio), 8))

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
                    screen.blit(b_text, (enemy.rect.centerx - b_text.get_width() // 2, b_y - 16))
                    break