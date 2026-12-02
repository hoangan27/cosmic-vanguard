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

class GameManager:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.running = True

        self.state_manager = StateManager()
        self.input_handler = InputHandler()
        self.collision_manager = CollisionManager()
        self.sound_engine = SoundEngine()
        self.starfield = Starfield() # Dùng lại Starfield cũ
        self.hud = HUD()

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
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE and self.state_manager.current_state in [STATE_PLAYING, STATE_PAUSED]:
                    self.state_manager.toggle_pause()

                if self.state_manager.current_state == STATE_MENU:
                    if event.key == pygame.K_SPACE:
                        self.state_manager.change_state(STATE_PLAYING)

                elif self.state_manager.current_state == STATE_GAMEOVER:
                    if event.key == pygame.K_r:
                        self.reset_game()
                        self.state_manager.change_state(STATE_PLAYING)

    def update(self):
        if self.state_manager.current_state != STATE_PLAYING:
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

        # Update entities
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
        self.starfield.update_and_draw(self.screen) # Vẽ lại sao bay

        state = self.state_manager.current_state

        if state == STATE_MENU:
            font_title = pygame.font.SysFont("Arial", 50, bold=True)
            font_prompt = pygame.font.SysFont("Arial", 25)
            title = font_title.render("COSMIC VANGUARD", True, WHITE)
            prompt = font_prompt.render("Press SPACE to Start", True, GREEN)
            self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 100))
            self.screen.blit(prompt, (WIDTH // 2 - prompt.get_width() // 2, HEIGHT // 2 + 50))

        elif state in [STATE_PLAYING, STATE_PAUSED]:
            self.all_sprites.draw(self.screen)
            self.enemies.draw(self.screen)
            self.player_bullets.draw(self.screen)
            self.enemy_bullets.draw(self.screen)
            self.powerups.draw(self.screen)
            self.explosions.draw(self.screen)

            self.hud.draw(self.screen, self.player, self.score, self.phase, self.enemies)

            # Thông báo chuyển Phase
            if self.phase_notification_timer > 0:
                font_phase = pygame.font.SysFont("Arial", 55, bold=True)
                text = font_phase.render(f"PHASE {self.phase}", True, YELLOW)
                text.set_alpha(min(255, self.phase_notification_timer * 3))
                self.screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 200))

            if state == STATE_PAUSED:
                font_pause = pygame.font.SysFont("Arial", 40, bold=True)
                pause_text = font_pause.render("PAUSED", True, WHITE)
                self.screen.blit(pause_text, (WIDTH // 2 - pause_text.get_width() // 2, HEIGHT // 2))

        elif state == STATE_GAMEOVER:
            font_over = pygame.font.SysFont("Arial", 50, bold=True)
            font_prompt = pygame.font.SysFont("Arial", 25)
            game_over_text = font_over.render("GAME OVER", True, RED)
            score_text = font_prompt.render(f"Final Score: {self.score}", True, WHITE)
            restart_text = font_prompt.render("Press R to Restart", True, WHITE)

            self.screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 120))
            self.screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2 - 30))
            self.screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 20))

        pygame.display.flip()