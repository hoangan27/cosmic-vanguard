import pygame
import random
from src.settings import *
from src.entities.player import Player
from src.entities.enemy import Enemy
from src.entities.boss import Boss
from src.entities.powerup import PowerUp
from src.systems.collision_manager import CollisionManager
from src.systems.state_manager import StateManager
from src.systems.input_handler import InputHandler
from src.systems.sound_engine import SoundEngine
from src.systems.effects import Starfield, Explosion
from src.ui.hud import HUD
from src.ui.menu import Menu, InstructionsScreen   # <--- THÊM DÒNG NÀY

class GameManager:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.running = True

        self.state_manager = StateManager()
        self.input_handler = InputHandler()
        self.collision_manager = CollisionManager()
        self.sound_engine = SoundEngine()
        self.starfield = Starfield()
        self.hud = HUD()
        
        # Khởi tạo Menu và Instructions (MỚI)
        self.menu = Menu()
        self.instructions = InstructionsScreen()

        self.reset_game()

    def reset_game(self):
        self.phase = 1
        self.score = 0
        self.player = Player(self.sound_engine)

        self.all_sprites = pygame.sprite.Group(self.player)
        self.player_bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()

        self.spawn_timer = 0
        self.next_boss_score = 1000
        self.phase_notification_timer = 0

    def next_phase(self):
        self.phase += 1
        self.player.level_up()
        self.next_boss_score = self.score + 1000 * self.phase
        self.phase_notification_timer = 120

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

    def handle_events(self):
        state = self.state_manager.current_state

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                continue

            # ===== XỬ LÝ MENU =====
            if state == STATE_MENU:
                action = self.menu.handle_event(event)
                if action == "start":
                    self.reset_game()  # Reset trước khi chơi
                    self.state_manager.change_state(STATE_PLAYING)
                elif action == "help":
                    self.state_manager.change_state(STATE_INSTRUCTIONS)
                elif action == "quit":
                    self.running = False
            
            # ===== XỬ LÝ HƯỚNG DẪN =====
            elif state == STATE_INSTRUCTIONS:
                action = self.instructions.handle_event(event)
                if action == "back":
                    self.state_manager.change_state(STATE_MENU)
            
            # ===== XỬ LÝ TRONG GAME =====
            elif state in [STATE_PLAYING, STATE_PAUSED]:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.state_manager.toggle_pause()
            
            # ===== XỬ LÝ GAME OVER =====
            elif state == STATE_GAMEOVER:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.reset_game()
                    self.state_manager.change_state(STATE_PLAYING)
                # Click chuột để về menu
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.state_manager.change_state(STATE_MENU)

    def update(self):
        state = self.state_manager.current_state

        if state == STATE_MENU:
            self.menu.update()
            self.starfield.update_and_draw(self.screen)  # Sao bay ở menu cũng được update
            return

        if state == STATE_INSTRUCTIONS:
            return

        if state != STATE_PLAYING:
            return

        dx, dy = self.input_handler.get_movement_input()
        angle = self.input_handler.get_mouse_angle(self.player.rect)
        is_shooting = self.input_handler.is_shooting()

        self.player.update(dx, dy, angle, is_shooting, self.player_bullets)

        # Spawn quái
        boss_alive = any(isinstance(e, Boss) for e in self.enemies)
        if not boss_alive:
            self.spawn_timer += 1
            if self.spawn_timer > 60:
                e_type = random.choice(["MELEE", "RANGED"])
                self.enemies.add(Enemy(self.player, e_type, self.phase))
                self.spawn_timer = 0

        if self.score >= self.next_boss_score and not boss_alive:
            self.enemies.add(Boss(self.player, self.phase))

        self.player_bullets.update()
        self.enemies.update(self.enemy_bullets, self.enemies)
        self.enemy_bullets.update()
        self.powerups.update()
        self.explosions.update()

        if self.phase_notification_timer > 0:
            self.phase_notification_timer -= 1

        self.collision_manager.check_all_collisions(self)

        if self.player.hp <= 0:
            self.state_manager.change_state(STATE_GAMEOVER)

    def draw(self):
        self.screen.fill(BLACK)
        self.starfield.update_and_draw(self.screen)

        state = self.state_manager.current_state

        # ===== VẼ MENU =====
        if state == STATE_MENU:
            self.menu.draw(self.screen)

        # ===== VẼ HƯỚNG DẪN =====
        elif state == STATE_INSTRUCTIONS:
            self.instructions.draw(self.screen)

        # ===== VẼ GAME =====
        elif state in [STATE_PLAYING, STATE_PAUSED]:
            self.all_sprites.draw(self.screen)
            self.enemies.draw(self.screen)
            self.player_bullets.draw(self.screen)
            self.enemy_bullets.draw(self.screen)
            self.powerups.draw(self.screen)
            self.explosions.draw(self.screen)

            self.hud.draw(self.screen, self.player, self.score, self.phase, self.enemies)

            if self.phase_notification_timer > 0:
                font_phase = pygame.font.SysFont("Arial", 55, bold=True)
                text = font_phase.render(f"PHASE {self.phase}", True, YELLOW)
                text.set_alpha(min(255, self.phase_notification_timer * 3))
                self.screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 200))

            if state == STATE_PAUSED:
                # Overlay tối
                overlay = pygame.Surface((WIDTH, HEIGHT))
                overlay.set_alpha(150)
                overlay.fill(BLACK)
                self.screen.blit(overlay, (0, 0))
                
                font_pause = pygame.font.SysFont("Arial", 40, bold=True)
                pause_text = font_pause.render("PAUSED", True, WHITE)
                hint = pygame.font.SysFont("Arial", 20).render("Press ESC to resume", True, WHITE)
                self.screen.blit(pause_text, (WIDTH // 2 - pause_text.get_width() // 2, HEIGHT // 2 - 20))
                self.screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT // 2 + 40))

        # ===== VẼ GAME OVER =====
        elif state == STATE_GAMEOVER:
            font_over = pygame.font.SysFont("Arial", 50, bold=True)
            font_prompt = pygame.font.SysFont("Arial", 22)
            game_over_text = font_over.render("GAME OVER", True, RED)
            score_text = font_prompt.render(f"Final Score: {self.score}", True, YELLOW)
            restart_text = font_prompt.render("Press R to Restart", True, WHITE)
            menu_text = font_prompt.render("Click to return to Menu", True, WHITE)
            
            self.screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 150))
            self.screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2 - 60))
            self.screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2))
            self.screen.blit(menu_text, (WIDTH // 2 - menu_text.get_width() // 2, HEIGHT // 2 + 50))

        pygame.display.flip()