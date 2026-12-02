import pygame
from src.systems.utils import resource_path

class SoundEngine:
    def __init__(self):
        self.enabled = True
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.set_num_channels(16)
        except Exception:
            self.enabled = False
            return

        # Load SFX
        try:
            self.shoot_sound = pygame.mixer.Sound(resource_path("assets/sounds/shoot.wav"))
            self.shoot_sound.set_volume(0.15)
        except Exception:
            self.shoot_sound = None

        try:
            self.explosion_sound = pygame.mixer.Sound(resource_path("assets/sounds/explosion.wav"))
            self.explosion_sound.set_volume(0.3)
        except Exception:
            self.explosion_sound = None

        # Load BGM (nhạc nền loop vô tận)
        try:
            pygame.mixer.music.load(resource_path("assets/sounds/bgm.mp3"))
            pygame.mixer.music.set_volume(0.3)
            pygame.mixer.music.play(-1)
        except Exception:
            pass

    def play_shoot(self):
        if self.enabled and self.shoot_sound:
            self.shoot_sound.play()

    def play_explosion(self):
        if self.enabled and self.explosion_sound:
            self.explosion_sound.play()