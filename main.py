import pygame
from src.game_manager import GameManager

def main():
    pygame.init()
    pygame.mixer.init() # Khởi tạo âm thanh
    game = GameManager()
    game.run()
    pygame.quit()

if __name__ == "__main__":
    main()