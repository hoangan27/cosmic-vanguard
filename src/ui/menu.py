import pygame
from src.settings import WIDTH, HEIGHT, WHITE, YELLOW, GREEN, RED, GRAY, CYAN

class Button:
    """Nút bấm có hiệu ứng hover (đổi màu khi rê chuột)"""
    def __init__(self, text, center_x, center_y, width=240, height=60, color=WHITE, hover_color=YELLOW):
        self.text = text
        self.rect = pygame.Rect(0, 0, width, height)
        self.rect.center = (center_x, center_y)
        self.color = color
        self.hover_color = hover_color
        self.font = pygame.font.SysFont("Arial", 28, bold=True)

    def is_hovered(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False

    def draw(self, screen, mouse_pos):
        hovered = self.is_hovered(mouse_pos)
        # Màu nền nút
        bg_color = (40, 40, 70) if not hovered else (70, 70, 120)
        border_color = self.hover_color if hovered else self.color
        
        pygame.draw.rect(screen, bg_color, self.rect, border_radius=10)
        pygame.draw.rect(screen, border_color, self.rect, 3, border_radius=10)
        
        # Text
        text_color = self.hover_color if hovered else self.color
        text_surf = self.font.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)


class Menu:
    """Menu chính với 3 nút: START, INSTRUCTIONS, QUIT"""
    def __init__(self):
        self.title_font = pygame.font.SysFont("Arial", 52, bold=True)
        self.subtitle_font = pygame.font.SysFont("Arial", 18)
        
        # Tạo 3 nút (Đã đổi sang tiếng Anh)
        self.btn_start = Button("START", WIDTH // 2, HEIGHT // 2 - 30, hover_color=GREEN)
        self.btn_help = Button("INSTRUCTIONS", WIDTH // 2, HEIGHT // 2 + 60, hover_color=CYAN)
        self.btn_quit = Button("QUIT", WIDTH // 2, HEIGHT // 2 + 150, hover_color=RED)
        self.buttons = [self.btn_start, self.btn_help, self.btn_quit]
        
        self.animation_timer = 0

    def update(self):
        self.animation_timer += 1

    def handle_event(self, event):
        """Trả về hành động: 'start', 'help', 'quit', hoặc None"""
        for btn in self.buttons:
            if btn.is_clicked(event):
                if btn == self.btn_start:
                    return "start"
                elif btn == self.btn_help:
                    return "help"
                elif btn == self.btn_quit:
                    return "quit"
        return None

    def draw(self, screen):
        # Tiêu đề
        title = self.title_font.render("COSMIC VANGUARD", True, WHITE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 250))
        
        # Subtitle nhấp nháy
        alpha = 150 + int(100 * abs((self.animation_timer % 120) - 60) / 60)
        subtitle = self.subtitle_font.render("2D Space Shooter", True, CYAN)
        subtitle.set_alpha(alpha)
        screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, HEIGHT // 2 - 180))
        
        # Vẽ các nút
        mouse_pos = pygame.mouse.get_pos()
        for btn in self.buttons:
            btn.draw(screen, mouse_pos)
        
        # Hint ở dưới
        hint = self.subtitle_font.render("Press ESC to pause during gameplay", True, GRAY)
        screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 40))


class InstructionsScreen:
    """Trang hướng dẫn điều khiển (English)"""
    def __init__(self):
        self.title_font = pygame.font.SysFont("Arial", 36, bold=True)
        self.font = pygame.font.SysFont("Arial", 20)
        self.btn_back = Button("BACK", WIDTH // 2, HEIGHT - 100, hover_color=GREEN)

    def handle_event(self, event):
        if self.btn_back.is_clicked(event):
            return "back"
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "back"
        return None

    def draw(self, screen):
        # Tiêu đề
        title = self.title_font.render("INSTRUCTIONS", True, YELLOW)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))

        # Danh sách điều khiển (English)
        lines = [
            ("MOVEMENT", "W / A / S / D"),
            ("AIM", "Move Mouse"),
            ("SHOOT", "Left Click / Space"),
            ("PAUSE", "ESC"),
            ("", ""),
            ("TIPS:", ""),
            ("- Collect green items to heal HP", ""),
            ("- Collect yellow items for rapid fire", ""),
            ("- Defeat the BOSS to advance phases!", ""),
        ]

        y_start = 180
        for i, (label, value) in enumerate(lines):
            color = YELLOW if label == "TIPS:" else WHITE
            label_surf = self.font.render(label, True, color)
            screen.blit(label_surf, (40, y_start + i * 42))
            
            if value:
                value_surf = self.font.render(value, True, CYAN)
                screen.blit(value_surf, (250, y_start + i * 42))

        # Nút quay lại
        mouse_pos = pygame.mouse.get_pos()
        self.btn_back.draw(screen, mouse_pos)