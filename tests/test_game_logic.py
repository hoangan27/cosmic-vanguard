import json
from pathlib import Path

import pygame

from src.entities.bullet import Bullet
from src.entities.player import Player
from src.entities.boss import Boss
from src.entities.enemy import Enemy
from src.entities.powerup import PowerUp
from src.game_manager import GameManager
from src.systems.boss_ai import BossAI
from src.systems.collision_manager import CollisionManager
from src.systems.player_behavior import PlayerBehaviorTracker
from src.systems.run_statistics import RunStatistics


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


def test_boss_ai_uses_barrage_when_boss_health_is_low(pygame_session):
    ai = BossAI()

    skill = ai.choose_skill(
        boss_hp_ratio=0.2,
        player_hp_ratio=0.8,
        distance=500,
        minion_count=0,
        player_bullet_count=5,
    )

    assert skill == "BARRAGE"


def test_boss_ai_uses_radial_when_player_is_close(pygame_session):
    ai = BossAI()

    skill = ai.choose_skill(
        boss_hp_ratio=0.8,
        player_hp_ratio=1.0,
        distance=200,
        minion_count=1,
        player_bullet_count=5,
    )

    assert skill == "RADIAL"


def test_boss_has_complete_ai_skill_set(pygame_session):
    boss = Boss(Player())

    assert boss.skills == ["SPREAD", "RADIAL", "SUMMON", "LASER", "BARRAGE"]


def test_player_behavior_tracker_detects_horizontal_movement_and_shooting():
    tracker = PlayerBehaviorTracker()
    for _ in range(20):
        tracker.update(1, 0, True, 5)

    assert tracker.horizontal_movement_ratio == 1
    assert tracker.shooting_ratio == 1
    assert tracker.predicted_position(Player(), 10)[0] > Player().rect.centerx


def test_boss_ai_adapts_to_player_moving_horizontally(pygame_session):
    tracker = PlayerBehaviorTracker()
    for _ in range(20):
        tracker.update(1, 0, False, 5)

    skill = BossAI().choose_skill(
        boss_hp_ratio=0.8,
        player_hp_ratio=1.0,
        distance=400,
        player_behavior=tracker,
    )

    assert skill == "LASER"


def test_ranged_enemy_keeps_more_distance_from_aggressive_player(pygame_session):
    player = Player()
    enemy = Enemy(player, "RANGED")
    enemy.rect.center = (player.rect.centerx, player.rect.centery + 300)
    initial_y = enemy.rect.y
    behavior = PlayerBehaviorTracker()
    for _ in range(20):
        behavior.update(0, 0, True, player.speed)

    enemy.update(pygame.sprite.Group(), player_behavior=behavior)

    assert enemy.rect.y > initial_y


def test_enemy_laser_uses_laser_art_and_speed(pygame_session):
    bullet = Bullet(100, 100, 0, is_enemy=True, bullet_type="laser")

    assert bullet.bullet_type == "laser"
    assert bullet.speed == 8
    assert bullet.original_image.get_size() == (6, 30)


def test_boss_warns_before_firing_laser(pygame_session):
    boss = Boss(Player())
    boss.current_skill_index = boss.skills.index("LASER")
    boss.attack_cooldown = 0
    boss.skill_timer = 180
    bullets = pygame.sprite.Group()
    enemies = pygame.sprite.Group(boss)

    boss.update(bullets, enemies, pygame.sprite.Group())

    assert boss.telegraph_timer == 36
    assert len(bullets) == 0
    boss.draw_telegraph(pygame.display.get_surface())

    for _ in range(35):
        boss.update(bullets, enemies, pygame.sprite.Group())

    assert boss.telegraph_timer == 1
    assert len(bullets) == 0

    boss.update(bullets, enemies, pygame.sprite.Group())

    assert boss.telegraph_timer == 0
    assert len(bullets) == 3
    assert all(bullet.bullet_type == "laser" for bullet in bullets)


def test_phase_transition_offers_three_upgrades_and_applies_choice(pygame_session):
    from src.settings import STATE_PLAYING, STATE_SKILL_CARD, STATE_UPGRADE

    game = GameManager(pygame.display.get_surface())
    game.next_phase()

    assert game.phase == 2
    assert game.player.level == 2
    assert game.state_manager.current_state == STATE_UPGRADE
    assert len(game.upgrade_choices) == 3

    selected = game.upgrade_choices[game.menu_system.selected_upgrade]
    original_damage = game.player.damage
    game.menu_system.handle_upgrade_events(
        pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN),
        game,
    )

    assert game.state_manager.current_state == STATE_SKILL_CARD
    assert game.upgrade_choices == []
    if selected["id"] == "damage":
        assert game.player.damage == original_damage + 4
    game.apply_skill_card(game.skill_card_choices[0])
    assert game.state_manager.current_state == STATE_PLAYING


def test_run_statistics_are_saved_once(pygame_session, tmp_path):
    game = GameManager(pygame.display.get_surface())
    game.run_statistics_file = tmp_path / "run_stats.json"
    game.score = 250
    game.run_statistics.record_frame(2)
    game.run_statistics.record_projectiles("WEAPON_DOUBLE", 3)
    game.run_statistics.record_damage(12)
    game.run_statistics.record_enemy_defeat(False)
    game.run_statistics.record_boss_encounter()
    game.run_statistics.record_enemy_defeat(True)

    game.finish_run()
    game.reset_game()
    game.score = 300
    game.run_statistics.record_frame(1)
    game.finish_run()
    summary = json.loads(game.run_statistics_file.read_text(encoding="utf-8"))
    first_run = summary["history"][0]

    assert summary["score"] == 300
    assert first_run["projectiles_fired"] == 3
    assert first_run["damage_received"] == 12
    assert first_run["enemies_defeated"] == 1
    assert first_run["bosses_encountered"] == 1
    assert first_run["bosses_defeated"] == 1
    assert first_run["boss_win_rate"] == 1.0
    assert len(summary["history"]) == 2
    assert first_run["score"] == 250
    assert first_run["weapon_usage"] == {"WEAPON_DOUBLE": 3}


def test_melee_enemy_predicts_horizontal_player_movement(pygame_session):
    player = Player()
    player.rect.center = (270, 400)
    moving_right = PlayerBehaviorTracker()
    moving_left = PlayerBehaviorTracker()
    for _ in range(20):
        moving_right.update(1, 0, False, player.speed)
        moving_left.update(-1, 0, False, player.speed)

    enemy_right = Enemy(player, "MELEE")
    enemy_left = Enemy(player, "MELEE")
    enemy_right.rect.center = (270, 200)
    enemy_left.rect.center = (270, 200)
    initial_right_x = enemy_right.rect.x
    initial_left_x = enemy_left.rect.x

    enemy_right.update(pygame.sprite.Group(), player_behavior=moving_right)
    enemy_left.update(pygame.sprite.Group(), player_behavior=moving_left)

    assert enemy_right.rect.x - initial_right_x > enemy_left.rect.x - initial_left_x


def test_enemy_waves_spawn_including_fourth_bonus_wave(pygame_session):
    game = GameManager(pygame.display.get_surface())
    game.wave_number = 3

    game.spawn_wave()

    assert game.wave_number == 4
    assert len(game.enemies) == 5
    assert all(enemy.enemy_type == "BONUS" for enemy in game.enemies)
    assert game.wave_notice_timer > 0


def test_boss_spawns_after_tenth_wave_is_cleared(pygame_session):
    game = GameManager(pygame.display.get_surface())
    game.wave_number = 9

    assert not game.spawn_boss_if_due()

    game.wave_number = 10
    game.enemies.add(Enemy(game.player, "MELEE"))
    assert not game.spawn_boss_if_due()

    game.enemies.empty()
    assert game.spawn_boss_if_due()
    assert any(isinstance(enemy, Boss) for enemy in game.enemies)
    assert game.run_statistics.bosses_encountered == 1


def test_next_boss_is_scheduled_ten_waves_later(pygame_session):
    game = GameManager(pygame.display.get_surface())
    game.wave_number = 10

    game.next_phase()

    assert game.next_boss_wave == 20
    assert not game.spawn_boss_if_due()


def test_bonus_enemy_drop_rewards_on_defeat(pygame_session):
    game = GameManager(pygame.display.get_surface())
    bonus = Enemy(game.player, "BONUS")
    bonus.hp = 1
    bonus.rect.center = (100, 100)
    game.enemies.add(bonus)
    game.player_bullets.add(Bullet(100, 100, 0, damage=10))

    CollisionManager().check_all_collisions(game)

    assert bonus not in game.enemies
    assert game.score == 250
    assert len(game.powerups) == 1
    assert next(iter(game.powerups)).type == "SCORE"


def test_bonus_enemy_moves_across_screen_without_harming_player(pygame_session):
    game = GameManager(pygame.display.get_surface())
    bonus = Enemy(game.player, "BONUS")
    bonus.rect.center = game.player.rect.center
    bonus.formation_direction = 1
    initial_x = bonus.rect.x
    game.enemies.add(bonus)

    bonus.update(game.enemy_bullets, game.enemies)
    CollisionManager().check_all_collisions(game)

    assert bonus.rect.x > initial_x
    assert game.player.hp == game.player.max_hp


def test_collectible_powerups_apply_score_and_bomb_effects(pygame_session):
    game = GameManager(pygame.display.get_surface())
    game.powerups.add(PowerUp(*game.player.rect.center, "SCORE"))
    game.enemy_bullets.add(Bullet(100, 100, 0, is_enemy=True))
    game.powerups.add(PowerUp(*game.player.rect.center, "BOMB"))

    CollisionManager().check_all_collisions(game)

    assert game.score == 250
    assert len(game.enemy_bullets) == 0
    assert len(game.powerups) == 0


def test_rapid_and_missile_weapons_have_distinct_projectiles(pygame_session):
    player = Player()
    bullets = pygame.sprite.Group()
    player.weapon_type = "WEAPON_RAPID"
    player.shoot(bullets)

    rapid_bullet = next(iter(bullets))
    assert rapid_bullet.bullet_type == "rapid"
    assert rapid_bullet.damage == player.damage * 0.7
    assert player.shoot_cooldown == 5

    bullets.empty()
    player.weapon_type = "WEAPON_MISSILE"
    player.shoot_cooldown = 0
    player.shoot(bullets)

    missile = next(iter(bullets))
    assert missile.bullet_type == "heavy"
    assert missile.damage == player.damage * 2.2
    assert missile.speed == 7


def test_new_bullets_and_powerups_load_custom_art(pygame_session):
    rapid = Bullet(100, 100, 0, bullet_type="rapid")
    missile = Bullet(100, 100, 0, bullet_type="heavy")

    assert rapid.original_image.get_size() == (8, 24)
    assert rapid.speed == 14
    assert missile.original_image.get_size() == (18, 24)

    for powerup_type, asset_name in (
        ("WEAPON_RAPID", "powerup_rapid_cannon.png"),
        ("WEAPON_MISSILE", "powerup_missile.png"),
        ("SCORE", "powerup_score.png"),
        ("BOMB", "powerup_bomb.png"),
    ):
        powerup = PowerUp(100, 100, powerup_type)
        assert powerup.image.get_size() == (30, 30)
        assert (Path("assets") / "images" / asset_name).is_file()


def test_active_skill_cards_are_selected_after_passive_upgrade(pygame_session):
    from src.settings import STATE_PLAYING, STATE_SKILL_CARD

    game = GameManager(pygame.display.get_surface())
    game.next_phase()
    passive_upgrade = game.upgrade_choices[0]
    game.apply_upgrade(passive_upgrade)

    assert game.state_manager.current_state == STATE_SKILL_CARD
    assert len(game.skill_card_choices) == 3

    card = game.skill_card_choices[0]
    game.apply_skill_card(card)
    assert game.player.active_skill == card["id"]
    assert game.state_manager.current_state == STATE_PLAYING


def test_upgrade_and_skill_card_menus_render(pygame_session):
    game = GameManager(pygame.display.get_surface())
    game.next_phase()
    game.draw()

    game.apply_upgrade(game.upgrade_choices[0])
    game.draw()


def test_active_bomb_skill_clears_projectiles_and_uses_cooldown(pygame_session):
    player = Player()
    player.active_skill = "BOMB"
    bullets = pygame.sprite.Group(
        Bullet(100, 100, 0, is_enemy=True),
        Bullet(120, 100, 0, is_enemy=True),
    )

    assert player.activate_skill(bullets)
    assert len(bullets) == 0
    assert player.active_skill_cooldown == 600
    assert not player.activate_skill(bullets)
