# src/game_manager.py
import pygame
import random

from src.settings import *
from src.entities.player import Player
from src.entities.enemy import Enemy
from src.systems.collision_manager import CollisionManager
from src.ui.hud import HUD


class GameManager:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Cosmic Vanguard")
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "MENU"

        self.all_sprites = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()

        self.player = None
        self.score = 0
        self.collision_manager = CollisionManager()
        self.hud = HUD()

        self.enemy_spawn_timer = 0
        self.enemy_spawn_interval = ENEMY_SPAWN_TIME
        self.start_time = 0
        self.next_boss_score = 1000

        # ✅ Thời gian hiển thị cảnh báo boss (ms)
        self.boss_warning_timer = 0
        self.boss_warning_duration = 1500

    def reset_game(self):
        self.all_sprites.empty()
        self.enemies.empty()
        self.player_bullets.empty()
        self.enemy_bullets.empty()
        self.powerups.empty()

        self.score = 0
        self.player = Player(WIDTH // 2, HEIGHT - 100)
        self.all_sprites.add(self.player)
        self.enemy_spawn_timer = 0
        self.start_time = pygame.time.get_ticks()
        self.next_boss_score = 1000
        self.boss_warning_timer = 0
        self.state = "PLAYING"

    def spawn_enemy(self):
        elapsed = pygame.time.get_ticks() - self.start_time
        has_boss = any(e.enemy_type == "boss" for e in self.enemies)

        if self.score >= self.next_boss_score and not has_boss:
            enemy_type = "boss"
            self.next_boss_score += 2000
            # ✅ Kích hoạt cảnh báo
            self.boss_warning_timer = self.boss_warning_duration
        elif elapsed > 10000 and random.random() < 0.4:
            enemy_type = "shooter"
        else:
            enemy_type = "basic"

        side = random.randint(0, 3)
        if side == 0:   x, y = random.randint(0, WIDTH), -40
        elif side == 1: x, y = random.randint(0, WIDTH), HEIGHT + 40
        elif side == 2: x, y = -40, random.randint(0, HEIGHT)
        else:           x, y = WIDTH + 40, random.randint(0, HEIGHT)

        enemy = Enemy(x, y, self.player, self.enemy_bullets, enemy_type)
        self.enemies.add(enemy)
        self.all_sprites.add(enemy)

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE and self.state == "MENU":
                        self.reset_game()
                    elif event.key == pygame.K_SPACE and self.state == "GAME_OVER":
                        self.reset_game()
                    elif event.key == pygame.K_ESCAPE:
                        if self.state == "PLAYING":
                            self.state = "PAUSED"
                        elif self.state == "PAUSED":
                            self.state = "PLAYING"

            if self.state == "MENU":
                self.draw_menu()
            elif self.state == "PLAYING":
                self.update(dt)
                self.draw()
            elif self.state == "PAUSED":
                self.draw_pause()
            elif self.state == "GAME_OVER":
                self.draw_game_over()

            pygame.display.flip()

    def update(self, dt):
        # ✅ Giảm timer cảnh báo boss
        if self.boss_warning_timer > 0:
            self.boss_warning_timer = max(0, self.boss_warning_timer - dt)

        has_boss = any(e.enemy_type == "boss" for e in self.enemies)

        # ✅ Nếu boss còn sống → KHÔNG spawn quái thường
        if not has_boss:
            self.enemy_spawn_timer += dt
            if self.enemy_spawn_timer >= self.enemy_spawn_interval:
                self.enemy_spawn_timer = 0
                self.spawn_enemy()

        # Bắn đạn
        mouse_pressed = pygame.mouse.get_pressed()[0]
        keys = pygame.key.get_pressed()
        if mouse_pressed or keys[pygame.K_SPACE]:
            before = set(self.player_bullets)
            self.player.shoot(self.player_bullets)
            for b in set(self.player_bullets) - before:
                self.all_sprites.add(b)

        for b in self.enemy_bullets:
            if b not in self.all_sprites:
                self.all_sprites.add(b)

        self.all_sprites.update()
        self.collision_manager.check_collisions(self)

        if self.player.hp <= 0:
            self.state = "GAME_OVER"

    # ---------------------------------------------------------------
    # VẼ
    # ---------------------------------------------------------------
    def draw(self):
        self.screen.fill(BLACK)
        self.all_sprites.draw(self.screen)
        self._draw_enemy_health_bars()
        self.hud.draw(self.screen, self.player, self.score)
        self._draw_boss_warning()   # ✅ vẽ cảnh báo nếu có

    def _draw_enemy_health_bars(self):
        for enemy in self.enemies:
            ratio = max(0, enemy.hp / enemy.max_hp)

            if enemy.enemy_type == "boss":
                bar_w, bar_h = 100, 10
            else:
                bar_w, bar_h = 30, 4

            bar_x = enemy.rect.centerx - bar_w // 2
            bar_y = enemy.rect.top - bar_h - 6

            # Nền
            pygame.draw.rect(self.screen, (50, 50, 50), (bar_x, bar_y, bar_w, bar_h))

            # Màu theo tỉ lệ
            if ratio > 0.6:
                color = GREEN
            elif ratio > 0.3:
                color = (255, 200, 0)
            else:
                color = RED

            fill_w = max(0, int(bar_w * ratio))
            if fill_w > 0:
                pygame.draw.rect(self.screen, color, (bar_x, bar_y, fill_w, bar_h))

            pygame.draw.rect(self.screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 1)

            # ✅ Nếu là boss → hiện SỐ máu phía trên thanh
            if enemy.enemy_type == "boss":
                font = pygame.font.SysFont("Arial", 16, bold=True)
                hp_text = font.render(f"{enemy.hp}/{enemy.max_hp}", True, WHITE)
                # Viền đen cho dễ đọc
                text_rect = hp_text.get_rect(center=(enemy.rect.centerx, bar_y - 12))
                outline = font.render(f"{enemy.hp}/{enemy.max_hp}", True, BLACK)
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    self.screen.blit(outline, (text_rect.x + dx, text_rect.y + dy))
                self.screen.blit(hp_text, text_rect)
                
    def _draw_boss_warning(self):
        """Vẽ thông báo WARNING khi boss xuất hiện (nhấp nháy)."""
        if self.boss_warning_timer <= 0:
            return

        # Nhấp nháy: cứ 250ms đảo trạng thái hiển thị
        blink = (pygame.time.get_ticks() // 250) % 2 == 0
        if not blink:
            return

        # Overlay đỏ mờ phủ toàn màn hình
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 0, 0, 40))
        self.screen.blit(overlay, (0, 0))

        # Chữ WARNING
        font_big = pygame.font.SysFont("Arial", 72, bold=True)
        font_small = pygame.font.SysFont("Arial", 28)

        warning = font_big.render("WARNING!", True, RED)
        boss_txt = font_small.render("BOSS APPROACHING", True, WHITE)

        # Viền đen cho chữ dễ đọc
        w_rect = warning.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30))
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            self.screen.blit(font_big.render("WARNING!", True, BLACK),
                             (w_rect.x + dx, w_rect.y + dy))
        self.screen.blit(warning, w_rect)

        b_rect = boss_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40))
        self.screen.blit(boss_txt, b_rect)

    def draw_menu(self):
        self.screen.fill(BLACK)
        font_big = pygame.font.SysFont("Arial", 48, bold=True)
        font_small = pygame.font.SysFont("Arial", 24)

        title = font_big.render("COSMIC VANGUARD", True, WHITE)
        start = font_small.render("Nhan SPACE de bat dau", True, GREEN)
        quit_txt = font_small.render("Nhan ESC de thoat", True, WHITE)

        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 80))
        self.screen.blit(start, (WIDTH // 2 - start.get_width() // 2, HEIGHT // 2))
        self.screen.blit(quit_txt, (WIDTH // 2 - quit_txt.get_width() // 2, HEIGHT // 2 + 40))

    def draw_pause(self):
        self.draw()
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))

        font = pygame.font.SysFont("Arial", 48, bold=True)
        txt = font.render("PAUSED", True, WHITE)
        hint = pygame.font.SysFont("Arial", 20).render("Nhan ESC de tiep tuc", True, WHITE)
        self.screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, HEIGHT // 2 - 40))
        self.screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT // 2 + 20))

    def draw_game_over(self):
        self.screen.fill(BLACK)
        font = pygame.font.SysFont("Arial", 56, bold=True)
        font_small = pygame.font.SysFont("Arial", 24)

        over = font.render("GAME OVER", True, RED)
        score_txt = font_small.render(f"Diem: {self.score}", True, WHITE)
        restart = font_small.render("Nhan SPACE de choi lai", True, GREEN)

        self.screen.blit(over, (WIDTH // 2 - over.get_width() // 2, HEIGHT // 2 - 100))
        self.screen.blit(score_txt, (WIDTH // 2 - score_txt.get_width() // 2, HEIGHT // 2 - 20))
        self.screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2, HEIGHT // 2 + 40))