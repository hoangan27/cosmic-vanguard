from pathlib import Path

import pygame

from src.entities.bullet import Bullet
from src.entities.player import Player
from src.game_manager import GameManager


def test_player_bullet_limit_is_enforced(pygame_session):
    player = Player()
    bullets = pygame.sprite.Group()

    for i in range(200):
        player.spawn_bullet(bullets, 270, 480, i * 0.01, damage=10)

    assert len(bullets) == 150


def test_bullet_is_removed_outside_screen(pygame_session):
    bullet = Bullet(-100, -100, 0)
    bullet.rect.right = -51

    bullet.update()

    assert bullet not in bullet.groups()


def test_high_score_updates_and_persists(pygame_session, tmp_path):
    screen = pygame.display.get_surface()
    game = GameManager(screen)
    game.high_score_file = tmp_path / "high_score.txt"
    game.high_score = game.load_high_score()

    game.score = 1250
    game.update_high_score()

    assert game.high_score == 1250
    assert game.high_score_file.read_text(encoding="utf-8") == "1250"


def test_high_score_load_rejects_negative_value(pygame_session, tmp_path):
    screen = pygame.display.get_surface()
    game = GameManager(screen)
    game.high_score_file = tmp_path / "high_score.txt"
    game.high_score_file.write_text("-500", encoding="utf-8")

    assert game.load_high_score() == 0


def test_game_over_menu_restart_changes_state(pygame_session):
    from src.settings import STATE_GAMEOVER, STATE_PLAYING

    game = GameManager(pygame.display.get_surface())
    game.state_manager.change_state(STATE_GAMEOVER)

    game.menu_system._execute_game_over_option(0, game)

    assert game.state_manager.current_state == STATE_PLAYING
