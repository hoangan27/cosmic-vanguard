import pygame
import random
import sys
import json
import logging
from pathlib import Path
from src.settings import *
from src.entities.player import Player
from src.entities.enemy import Enemy
from src.entities.boss import Boss
from src.entities.powerup import PowerUp
from src.systems.collision_manager import CollisionManager
from src.systems.state_manager import StateManager
from src.systems.input_handler import InputHandler
from src.systems.sound_engine import SoundEngine
from src.systems.player_behavior import PlayerBehaviorTracker
from src.systems.run_statistics import RunStatistics
from src.systems.effects import Starfield, Explosion
from src.ui.hud import HUD
from src.ui.menu import MenuSystem  # <-- Import hệ thống menu mới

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
        self.menu_system = MenuSystem()  # <-- Khởi tạo đối tượng MenuSystem

        runtime_dir = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent.parent
        self.runtime_dir = runtime_dir
        self.high_score_file = runtime_dir / "high_score.txt"
        self.run_statistics_file = runtime_dir / "run_stats.json"
        self.high_score = self.load_high_score()
        self.reset_game()

    def load_high_score(self):
        try:
            return max(0, int(self.high_score_file.read_text(encoding="utf-8").strip()))
        except (OSError, ValueError):
            return 0

    def update_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            try:
                self.high_score_file.write_text(str(self.high_score), encoding="utf-8")
            except OSError:
                pass

    def reset_game(self):
        if (hasattr(self, "run_statistics") and self.run_statistics.frames_survived
                and not self.run_finished):
            self.finish_run()

        self.phase = 1
        self.score = 0
        self.player = Player(self.sound_engine)
        self.player_behavior = PlayerBehaviorTracker()
        self.run_statistics = RunStatistics()
        self.run_finished = False
        self.upgrade_choices = []
        self.skill_card_choices = []
        self.wave_number = 0
        self.wave_timer = 60
        self.wave_notice_timer = 0

        self.all_sprites = pygame.sprite.Group(self.player)
        self.player_bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()

        self.spawn_timer = 0
        self.next_boss_wave = 10
        self.phase_notification_timer = 0

    def next_phase(self):
        self.phase += 1
        self.player.level_up()
        self.next_boss_wave += 10
        self.phase_notification_timer = 120
        upgrades = [
            {
                "id": "damage",
                "title": "WEAPON DAMAGE",
                "description": "Increase weapon damage by 4.",
            },
            {
                "id": "hull",
                "title": "REINFORCED HULL",
                "description": "Increase maximum HP by 25 and restore 25 HP.",
            },
            {
                "id": "speed",
                "title": "ENGINE BOOST",
                "description": "Increase movement speed by 0.6.",
            },
            {
                "id": "shield",
                "title": "ENERGY SHIELD",
                "description": "Activate a shield for 6 seconds.",
            },
            {
                "id": "weapon",
                "title": "WEAPON UPGRADE",
                "description": "Gain a weapon or raise its level (maximum level 3).",
            },
        ]
        self.upgrade_choices = random.sample(upgrades, 3)
        self.menu_system.selected_upgrade = 0
        self.state_manager.change_state(STATE_UPGRADE)

    def apply_upgrade(self, upgrade):
        if upgrade not in self.upgrade_choices:
            raise ValueError("Upgrade is not one of the current choices.")

        if upgrade["id"] == "damage":
            self.player.damage += 4
        elif upgrade["id"] == "hull":
            self.player.max_hp += 25
            self.player.hp = min(self.player.max_hp, self.player.hp + 25)
        elif upgrade["id"] == "speed":
            self.player.speed += 0.6
        elif upgrade["id"] == "shield":
            self.player.shield_timer = max(self.player.shield_timer, 360)
        elif upgrade["id"] == "weapon":
            weapon_types = [
                "normal",
                "WEAPON_DOUBLE",
                "WEAPON_SPREAD",
                "WEAPON_LASER",
                "WEAPON_RAPID",
                "WEAPON_MISSILE",
            ]
            if self.player.weapon_type != "normal" and self.player.weapon_level < 3:
                self.player.weapon_level += 1
            else:
                current_index = weapon_types.index(self.player.weapon_type)
                self.player.weapon_type = weapon_types[
                    (current_index + 1) % len(weapon_types)
                ]
                self.player.weapon_level = 1

        self.upgrade_choices = []
        cards = [
            {
                "id": "BOMB",
                "title": "BULLET CLEAR",
                "description": "Press E to clear enemy projectiles.",
            },
            {
                "id": "OVERDRIVE",
                "title": "OVERDRIVE",
                "description": "Press E for 7 seconds of rapid fire.",
            },
            {
                "id": "SHIELD",
                "title": "PHASE SHIELD",
                "description": "Press E to activate an 8 second shield.",
            },
            {
                "id": "REPAIR",
                "title": "EMERGENCY REPAIR",
                "description": "Press E to restore up to 50 HP.",
            },
        ]
        self.skill_card_choices = random.sample(cards, 3)
        self.menu_system.selected_skill_card = 0
        self.state_manager.change_state(STATE_SKILL_CARD)

    def apply_skill_card(self, card):
        if card not in self.skill_card_choices:
            raise ValueError("Skill card is not one of the current choices.")
        self.player.active_skill = card["id"]
        self.player.active_skill_cooldown = 0
        self.skill_card_choices = []
        self.enemy_bullets.empty()
        self.enemies.empty()
        self.state_manager.change_state(STATE_PLAYING)

    def spawn_wave(self):
        self.wave_number += 1
        self.wave_timer = 0
        self.wave_notice_timer = 150
        bonus_wave = self.wave_number % 4 == 0
        enemy_count = 5 if bonus_wave else min(12, 4 + self.phase + self.wave_number // 2)

        for index in range(enemy_count):
            if bonus_wave:
                enemy = Enemy(self.player, "BONUS", self.phase)
                enemy.hp = 1
                enemy.speed = 2.5 + self.phase * 0.2
                enemy.formation_direction = 1
                enemy.rect.center = (35 + index * 75, 140 + (index % 2) * 55)
            else:
                enemy_type = "RANGED" if index % 3 == 2 else "MELEE"
                enemy = Enemy(self.player, enemy_type, self.phase)
                center_offset = index - (enemy_count - 1) / 2
                enemy.rect.centerx = int(WIDTH / 2 + center_offset * 42)
                enemy.rect.centery = -50 - abs(center_offset) * 28
            self.enemies.add(enemy)

    def spawn_boss_if_due(self):
        if self.wave_number < self.next_boss_wave or self.enemies:
            return False

        self.enemies.add(Boss(self.player, self.phase))
        self.run_statistics.record_boss_encounter()
        return True

    def activate_player_skill(self):
        self.player.activate_skill(self.enemy_bullets)

    def finish_run(self):
        if self.run_finished:
            return

        summary = self.run_statistics.to_dict(self.score, FPS)
        history = []
        try:
            if self.run_statistics_file.exists():
                saved_data = json.loads(
                    self.run_statistics_file.read_text(encoding="utf-8")
                )
                if isinstance(saved_data, dict) and isinstance(saved_data.get("history"), list):
                    history = saved_data["history"]
                elif isinstance(saved_data, dict) and "score" in saved_data:
                    history = [saved_data]
                else:
                    raise ValueError("Run statistics file has an invalid format.")
        except (OSError, ValueError):
            logging.warning(
                "Could not read previous run statistics from %s; starting a new history.",
                self.run_statistics_file,
                exc_info=True,
            )

        history.append(summary.copy())
        summary["history"] = history[-20:]
        try:
            self.run_statistics_file.write_text(
                json.dumps(summary, indent=2),
                encoding="utf-8",
            )
        except OSError:
            logging.warning(
                "Could not save run statistics to %s",
                self.run_statistics_file,
                exc_info=True,
            )
        self.run_finished = True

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
                if self.run_statistics.frames_survived and not self.run_finished:
                    self.finish_run()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE and self.state_manager.current_state in [STATE_PLAYING, STATE_PAUSED]:
                    self.state_manager.toggle_pause()

            # Điều phối sự kiện dựa theo trạng thái hiện tại của game
            current_state = self.state_manager.current_state
            
            if current_state == STATE_MENU:
                self.menu_system.handle_main_events(event, self)

            elif current_state == STATE_PAUSED:
                self.menu_system.handle_pause_events(event, self)

            elif current_state == STATE_GAMEOVER:
                self.menu_system.handle_game_over_events(event, self)
            elif current_state == STATE_UPGRADE:
                self.menu_system.handle_upgrade_events(event, self)
            elif current_state == STATE_SKILL_CARD:
                self.menu_system.handle_skill_card_events(event, self)

            if (event.type == pygame.KEYDOWN and event.key == pygame.K_e
                    and self.state_manager.current_state == STATE_PLAYING):
                self.activate_player_skill()

    def update(self):
        if self.state_manager.current_state != STATE_PLAYING:
            return

        dx, dy = self.input_handler.get_movement_input()
        angle = self.input_handler.get_mouse_angle(self.player.rect)
        is_shooting = self.input_handler.is_shooting()

        self.run_statistics.record_frame(self.phase)
        bullet_count_before = len(self.player_bullets)
        self.player.update(dx, dy, angle, is_shooting, self.player_bullets)
        self.run_statistics.record_projectiles(
            self.player.weapon_type,
            len(self.player_bullets) - bullet_count_before,
        )
        self.player_behavior.update(dx, dy, is_shooting, self.player.speed)

        # Spawn staged enemy waves, with every fourth wave reserved for bonus targets.
        boss_alive = any(isinstance(e, Boss) for e in self.enemies)
        if not boss_alive:
            if self.wave_number >= self.next_boss_wave:
                self.spawn_boss_if_due()
            elif self.enemies:
                self.wave_timer = 0
            else:
                self.wave_timer += 1
                if self.wave_timer >= 120:
                    self.spawn_wave()

        # Update entities
        self.player_bullets.update()
        for enemy in list(self.enemies):
            if isinstance(enemy, Boss):
                enemy.player_behavior = self.player_behavior
                enemy.update(self.enemy_bullets, self.enemies, self.player_bullets)
            else:
                enemy.update(self.enemy_bullets, self.enemies, self.player_behavior)
        self.enemy_bullets.update()
        self.powerups.update()
        self.explosions.update()

        if self.phase_notification_timer > 0:
            self.phase_notification_timer -= 1
        if self.wave_notice_timer > 0:
            self.wave_notice_timer -= 1

        hp_before_collisions = self.player.hp
        self.collision_manager.check_all_collisions(self)
        self.run_statistics.record_damage(hp_before_collisions - self.player.hp)

        if self.player.hp <= 0:
            self.update_high_score()
            self.finish_run()
            self.state_manager.change_state(STATE_GAMEOVER)

    def draw(self):
        self.screen.fill(BLACK)
        self.starfield.update_and_draw(self.screen) # Vẽ hiệu ứng sao bay nền

        state = self.state_manager.current_state

        if state == STATE_MENU:
            # Gọi hàm vẽ Menu chính từ MenuSystem
            self.menu_system.draw_main_menu(self.screen, self.high_score)

        elif state in [STATE_PLAYING, STATE_PAUSED]:
            self.all_sprites.draw(self.screen)
            self.enemies.draw(self.screen)
            for enemy in self.enemies:
                if isinstance(enemy, Boss):
                    enemy.draw_telegraph(self.screen)
            self.player_bullets.draw(self.screen)
            self.enemy_bullets.draw(self.screen)
            self.powerups.draw(self.screen)
            self.explosions.draw(self.screen)

            self.hud.draw(self.screen, self.player, self.score, self.phase, self.enemies, self.high_score)
            self.hud.draw_wave_status(self.screen, self.wave_number, self.player)

            if self.wave_notice_timer > 0:
                wave_label = "BONUS WAVE!" if self.wave_number % 4 == 0 else f"WAVE {self.wave_number}"
                wave_color = YELLOW if self.wave_number % 4 == 0 else WHITE
                wave_text = self.hud.font.render(wave_label, True, wave_color)
                self.screen.blit(
                    wave_text,
                    (WIDTH // 2 - wave_text.get_width() // 2, HEIGHT // 2 - 100),
                )

            # Thông báo chuyển Phase
            if self.phase_notification_timer > 0:
                font_phase = pygame.font.SysFont("Arial", 55, bold=True)
                text = font_phase.render(f"PHASE {self.phase}", True, YELLOW)
                text.set_alpha(min(255, self.phase_notification_timer * 3))
                self.screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 200))

            if state == STATE_PAUSED:
                # Gọi hàm vẽ Pause Menu từ MenuSystem
                self.menu_system.draw_pause_menu(self.screen)

        elif state == STATE_GAMEOVER:
            self.menu_system.draw_game_over_menu(
                self.screen,
                self.score,
                self.high_score,
                self.run_statistics.to_dict(self.score, FPS),
            )
        elif state == STATE_UPGRADE:
            self.menu_system.draw_upgrade_menu(self.screen, self.phase, self.upgrade_choices)
        elif state == STATE_SKILL_CARD:
            self.menu_system.draw_skill_card_menu(
                self.screen,
                self.phase,
                self.skill_card_choices,
            )

        pygame.display.flip()