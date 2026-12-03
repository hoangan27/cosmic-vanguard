import pygame
from src.settings import (
    WIDTH, HEIGHT, WHITE, GREEN, YELLOW, RED,
    STATE_PLAYING, STATE_MENU, STATE_UPGRADE,
)

class MenuSystem:
    def __init__(self):
        self.font_title = pygame.font.SysFont("Arial", 45, bold=True)
        self.font_item = pygame.font.SysFont("Arial", 22, bold=True)
        self.font_desc = pygame.font.SysFont("Arial", 16)
        
        # Main Menu options
        self.main_options = ["START GAME", "CONTROLS", "QUIT"]
        self.selected_main = 0
        self.main_rects = []  # Lưu vùng chứa (Rect) của từng mục menu chính để check va chạm chuột
        
        # Pause Menu options
        self.pause_options = ["RESUME", "RESTART", "MAIN MENU"]
        self.selected_pause = 0
        self.pause_rects = []  # Lưu vùng chứa (Rect) của từng mục pause menu

        # Game Over Menu options
        self.game_over_options = ["RESTART", "MAIN MENU", "QUIT"]
        self.selected_game_over = 0
        self.game_over_rects = []
        self.selected_upgrade = 0
        self.upgrade_rects = []
        self.selected_skill_card = 0
        self.skill_card_rects = []
        
        self.show_controls = False

    def handle_main_events(self, event, game_manager):
        if self.show_controls:
            if event.type in [pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN]:
                self.show_controls = False
            return

        # Xử lý bàn phím
        if event.type == pygame.KEYDOWN:
            if event.key in [pygame.K_UP, pygame.K_w]:
                self.selected_main = (self.selected_main - 1) % len(self.main_options)
            elif event.key in [pygame.K_DOWN, pygame.K_s]:
                self.selected_main = (self.selected_main + 1) % len(self.main_options)
            elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                self._execute_main_option(self.selected_main, game_manager)

        # Xử lý rê chuột (Hover) để tự động đổi mục đang chọn
        elif event.type == pygame.MOUSEMOTION:
            mouse_pos = event.pos
            for i, rect in enumerate(self.main_rects):
                if rect.collidepoint(mouse_pos):
                    self.selected_main = i

        # Xử lý click chuột trái để chọn mục menu
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = event.pos
            for i, rect in enumerate(self.main_rects):
                if rect.collidepoint(mouse_pos):
                    self.selected_main = i
                    self._execute_main_option(i, game_manager)

    def _execute_main_option(self, index, game_manager):
        if index == 0:  # Start Game
            game_manager.state_manager.change_state(STATE_PLAYING)
        elif index == 1:  # Controls
            self.show_controls = True
        elif index == 2:  # Quit
            game_manager.running = False

    def handle_pause_events(self, event, game_manager):
        # Xử lý bàn phím
        if event.type == pygame.KEYDOWN:
            if event.key in [pygame.K_UP, pygame.K_w]:
                self.selected_pause = (self.selected_pause - 1) % len(self.pause_options)
            elif event.key in [pygame.K_DOWN, pygame.K_s]:
                self.selected_pause = (self.selected_pause + 1) % len(self.pause_options)
            elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                self._execute_pause_option(self.selected_pause, game_manager)

        # Xử lý rê chuột (Hover)
        elif event.type == pygame.MOUSEMOTION:
            mouse_pos = event.pos
            for i, rect in enumerate(self.pause_rects):
                if rect.collidepoint(mouse_pos):
                    self.selected_pause = i

        # Xử lý click chuột trái
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = event.pos
            for i, rect in enumerate(self.pause_rects):
                if rect.collidepoint(mouse_pos):
                    self.selected_pause = i
                    self._execute_pause_option(i, game_manager)

    def _execute_pause_option(self, index, game_manager):
        if index == 0:  # Resume
            game_manager.state_manager.toggle_pause()
        elif index == 1:  # Restart
            game_manager.reset_game()
            game_manager.state_manager.change_state(STATE_PLAYING)
        elif index == 2:  # Main Menu
            game_manager.reset_game()
            game_manager.state_manager.change_state(STATE_MENU)

    def draw_main_menu(self, screen, high_score=0):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))

        title = self.font_title.render("COSMIC VANGUARD", True, (0, 200, 255))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 3 - 60))

        if self.show_controls:
            desc_lines = [
                "--- CONTROLS INSTRUCTIONS ---",
                "W / A / S / D : Move spaceship",
                "Mouse : Aim weapon direction",
                "Left Click / SPACE : Shoot",
                "E : Activate selected skill card",
                "ESC : Pause game",
                "",
                "Click or press any key to go back..."
            ]
            for i, line in enumerate(desc_lines):
                color = GREEN if i == 0 else WHITE
                txt = self.font_item.render(line, True, color)
                screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, HEIGHT // 2 - 80 + i * 30))
        else:
            high_score_text = self.font_item.render(f"HIGH SCORE: {high_score}", True, YELLOW)
            screen.blit(high_score_text, (WIDTH // 2 - high_score_text.get_width() // 2, HEIGHT // 2 - 100))

            self.main_rects = []
            for i, option in enumerate(self.main_options):
                color = YELLOW if i == self.selected_main else WHITE
                prefix = "> " if i == self.selected_main else "   "
                txt = self.font_item.render(prefix + option, True, color)
                x = WIDTH // 2 - txt.get_width() // 2
                y = HEIGHT // 2 + i * 50
                # Tạo vùng chữ nhật (Rect) tương ứng với vị trí hiển thị của từng mục menu để bắt sự kiện chuột
                rect = pygame.Rect(x, y, txt.get_width(), txt.get_height())
                self.main_rects.append(rect)
                screen.blit(txt, (x, y))

    def handle_game_over_events(self, event, game_manager):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                self._execute_game_over_option(0, game_manager)
            elif event.key in [pygame.K_UP, pygame.K_w]:
                self.selected_game_over = (self.selected_game_over - 1) % len(self.game_over_options)
            elif event.key in [pygame.K_DOWN, pygame.K_s]:
                self.selected_game_over = (self.selected_game_over + 1) % len(self.game_over_options)
            elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                self._execute_game_over_option(self.selected_game_over, game_manager)
        elif event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(self.game_over_rects):
                if rect.collidepoint(event.pos):
                    self.selected_game_over = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.game_over_rects):
                if rect.collidepoint(event.pos):
                    self.selected_game_over = i
                    self._execute_game_over_option(i, game_manager)

    def handle_upgrade_events(self, event, game_manager):
        choice_count = len(game_manager.upgrade_choices)
        if choice_count == 0:
            return

        if event.type == pygame.KEYDOWN:
            if event.key in [pygame.K_UP, pygame.K_w, pygame.K_LEFT, pygame.K_a]:
                self.selected_upgrade = (self.selected_upgrade - 1) % choice_count
            elif event.key in [pygame.K_DOWN, pygame.K_s, pygame.K_RIGHT, pygame.K_d]:
                self.selected_upgrade = (self.selected_upgrade + 1) % choice_count
            elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                game_manager.apply_upgrade(game_manager.upgrade_choices[self.selected_upgrade])
        elif event.type == pygame.MOUSEMOTION:
            for index, rect in enumerate(self.upgrade_rects):
                if rect.collidepoint(event.pos):
                    self.selected_upgrade = index
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, rect in enumerate(self.upgrade_rects):
                if rect.collidepoint(event.pos):
                    self.selected_upgrade = index
                    game_manager.apply_upgrade(game_manager.upgrade_choices[index])

    def handle_skill_card_events(self, event, game_manager):
        choice_count = len(game_manager.skill_card_choices)
        if choice_count == 0:
            return

        if event.type == pygame.KEYDOWN:
            if event.key in [pygame.K_UP, pygame.K_w, pygame.K_LEFT, pygame.K_a]:
                self.selected_skill_card = (self.selected_skill_card - 1) % choice_count
            elif event.key in [pygame.K_DOWN, pygame.K_s, pygame.K_RIGHT, pygame.K_d]:
                self.selected_skill_card = (self.selected_skill_card + 1) % choice_count
            elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                game_manager.apply_skill_card(
                    game_manager.skill_card_choices[self.selected_skill_card]
                )
        elif event.type == pygame.MOUSEMOTION:
            for index, rect in enumerate(self.skill_card_rects):
                if rect.collidepoint(event.pos):
                    self.selected_skill_card = index
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, rect in enumerate(self.skill_card_rects):
                if rect.collidepoint(event.pos):
                    self.selected_skill_card = index
                    game_manager.apply_skill_card(
                        game_manager.skill_card_choices[index]
                    )

    def _execute_game_over_option(self, index, game_manager):
        if index == 0:
            game_manager.reset_game()
            game_manager.state_manager.change_state(STATE_PLAYING)
        elif index == 1:
            game_manager.reset_game()
            game_manager.state_manager.change_state(STATE_MENU)
        elif index == 2:
            game_manager.running = False

    def draw_game_over_menu(self, screen, score, high_score, statistics=None):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        title = self.font_title.render("GAME OVER", True, RED)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 3 - 100))

        final_score = self.font_item.render(f"FINAL SCORE: {score}", True, WHITE)
        screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, HEIGHT // 3 - 35))

        high_score_text = self.font_item.render(f"HIGH SCORE: {high_score}", True, YELLOW)
        screen.blit(high_score_text, (WIDTH // 2 - high_score_text.get_width() // 2, HEIGHT // 3 + 5))

        if statistics:
            duration = int(statistics["duration_seconds"])
            minutes, seconds = divmod(duration, 60)
            summary_text = self.font_desc.render(
                f"TIME: {minutes:02}:{seconds:02}  |  KILLS: "
                f"{statistics['enemies_defeated']}  |  DAMAGE: {statistics['damage_received']}",
                True,
                WHITE,
            )
            screen.blit(
                summary_text,
                (WIDTH // 2 - summary_text.get_width() // 2, HEIGHT // 3 + 45),
            )

        self.game_over_rects = []
        for i, option in enumerate(self.game_over_options):
            color = YELLOW if i == self.selected_game_over else WHITE
            prefix = "> " if i == self.selected_game_over else "   "
            text = self.font_item.render(prefix + option, True, color)
            x = WIDTH // 2 - text.get_width() // 2
            y = HEIGHT // 2 + i * 50
            rect = pygame.Rect(x, y, text.get_width(), text.get_height())
            self.game_over_rects.append(rect)
            screen.blit(text, (x, y))

    def draw_pause_menu(self, screen):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        title = self.font_title.render("PAUSED", True, WHITE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 3))

        self.pause_rects = []
        for i, option in enumerate(self.pause_options):
            color = YELLOW if i == self.selected_pause else WHITE
            prefix = "> " if i == self.selected_pause else "   "
            txt = self.font_item.render(prefix + option, True, color)
            x = WIDTH // 2 - txt.get_width() // 2
            y = HEIGHT // 2 + i * 50
            rect = pygame.Rect(x, y, txt.get_width(), txt.get_height())
            self.pause_rects.append(rect)
            screen.blit(txt, (x, y))

    def draw_upgrade_menu(self, screen, phase, choices):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        screen.blit(overlay, (0, 0))

        title = self.font_title.render(f"PHASE {phase} COMPLETE", True, GREEN)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 3 - 120))
        subtitle = self.font_item.render("CHOOSE ONE UPGRADE", True, YELLOW)
        screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, HEIGHT // 3 - 55))

        self.upgrade_rects = []
        for index, choice in enumerate(choices):
            y = HEIGHT // 2 - 25 + index * 95
            title_color = YELLOW if index == self.selected_upgrade else WHITE
            name = self.font_item.render(
                ("> " if index == self.selected_upgrade else "") + choice["title"],
                True,
                title_color,
            )
            description = self.font_desc.render(choice["description"], True, WHITE)
            rect = pygame.Rect(30, y - 8, WIDTH - 60, 70)
            self.upgrade_rects.append(rect)
            screen.blit(name, (WIDTH // 2 - name.get_width() // 2, y))
            screen.blit(description, (WIDTH // 2 - description.get_width() // 2, y + 32))

    def draw_skill_card_menu(self, screen, phase, cards):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 225))
        screen.blit(overlay, (0, 0))

        title = self.font_title.render(f"PHASE {phase}: SKILL CARD", True, GREEN)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 3 - 120))
        subtitle = self.font_item.render("CHOOSE ONE ACTIVE SKILL", True, YELLOW)
        screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, HEIGHT // 3 - 55))

        self.skill_card_rects = []
        for index, card in enumerate(cards):
            y = HEIGHT // 2 - 25 + index * 95
            color = YELLOW if index == self.selected_skill_card else WHITE
            name = self.font_item.render(
                ("> " if index == self.selected_skill_card else "") + card["title"],
                True,
                color,
            )
            description = self.font_desc.render(card["description"], True, WHITE)
            rect = pygame.Rect(30, y - 8, WIDTH - 60, 70)
            self.skill_card_rects.append(rect)
            screen.blit(name, (WIDTH // 2 - name.get_width() // 2, y))
            screen.blit(description, (WIDTH // 2 - description.get_width() // 2, y + 32))