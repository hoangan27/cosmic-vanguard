import pygame
import random
from src.settings import WIDTH, HEIGHT

class Starfield:
    """Hiệu ứng sao bay làm nền"""
    def __init__(self):
        self.stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT),
                       random.randint(1, 3)] for _ in range(120)]

    def update_and_draw(self, screen):
        for star in self.stars:
            star[1] += star[2]
            if star[1] > HEIGHT:
                star[0] = random.randint(0, WIDTH)
                star[1] = 0
            pygame.draw.circle(screen, (255, 255, 255), (star[0], star[1]), star[2])

class Explosion(pygame.sprite.Sprite):
    """Hiệu ứng nổ khi quái/boss chết"""
    def __init__(self, center, max_radius=40):
        super().__init__()
        self.max_radius = max_radius
        self.radius = 5
        self.timer = 15
        self.max_timer = 15
        self.image = pygame.Surface((max_radius * 2, max_radius * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=center)
        self._redraw()

    def _redraw(self):
        self.image.fill((0, 0, 0, 0))
        alpha = int(255 * (self.timer / self.max_timer))
        color = (255, random.randint(100, 200), 0, alpha)
        pygame.draw.circle(self.image, color,
                           (self.max_radius, self.max_radius), self.radius)

    def update(self):
        self.timer -= 1
        if self.timer <= 0:
            self.kill()
            return
        ratio = 1 - self.timer / self.max_timer
        self.radius = int(5 + (self.max_radius - 5) * ratio)
        self._redraw()