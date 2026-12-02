# src/ui/hud.py
import pygame
import math
from src.settings import *


class HUD:
    def __init__(self):
        pygame.font.init()
        self.font = pygame.font.SysFont("Arial", 20)
        self.small = pygame.font.SysFont("Arial", 16)

    def draw(self, screen, player, score):
        # Thanh máu
        bar_w, bar_h = 200, 20
        bar_x, bar_y = 10, 10
        pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_w, bar_h))
        ratio = max(0, player.hp / player.max_hp)
        pygame.draw.rect(screen, GREEN, (bar_x, bar_y, int(bar_w * ratio), bar_h))
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 2)

        hp_text = self.small.render(f"{player.hp}/{player.max_hp}", True, WHITE)
        screen.blit(hp_text, (bar_x + bar_w + 10, bar_y))

        # Điểm
        score_text = self.font.render(f"Score: {score}", True, WHITE)
        screen.blit(score_text, (10, 40))

        # Buff hiển thị
        y_offset = 70
        if player.rapid_fire_timer > 0:
            sec = player.rapid_fire_timer // 1000 + 1
            buff_text = self.font.render(f"RAPID FIRE {sec}s", True, BLUE)
            screen.blit(buff_text, (10, y_offset))
            y_offset += 25

        # ✅ SHIELD
        if player.shield_timer > 0:
            sec = player.shield_timer // 1000 + 1
            shield_text = self.font.render(f"SHIELD {sec}s", True, (255, 255, 0))
            screen.blit(shield_text, (10, y_offset))

        # ✅ Vẽ vòng tròn khiên quanh player
        self._draw_shield_ring(screen, player)

    def _draw_shield_ring(self, screen, player):
        """Vẽ vòng tròn phát sáng quanh player khi shield đang hoạt động."""
        if player.shield_timer <= 0:
            return

        # Bán kính lớn hơn kích thước player một chút
        radius = 30
        # Hiệu ứng nhấp nháy: độ dày thay đổi theo thời gian
        pulse = abs(math.sin(pygame.time.get_ticks() / 150))
        thickness = int(2 + pulse * 2)

        # Màu vàng, hơi trong suốt
        color = (255, 255, 0)
        pygame.draw.circle(screen, color, player.rect.center, radius, thickness)

        # Vòng ngoài mờ hơn (mô phỏng hào quang)
        faint = (255, 255, 150)
        pygame.draw.circle(screen, faint, player.rect.center, radius + 3, 1)