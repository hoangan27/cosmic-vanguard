import pygame
import sys
import traceback
import logging
from src.game_manager import GameManager
from src.settings import WIDTH, HEIGHT

def main():
    logging.basicConfig(
        filename="crash.log",
        level=logging.ERROR,
        format="%(asctime)s - %(levelname)s - %(message)s",
        encoding="utf-8",
    )

    pygame.init()
    try:
        pygame.mixer.init()
    except Exception as e:
        print("Lỗi âm thanh (không ảnh hưởng game):", e)
        
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Cosmic Vanguard")
    
    try:
        game = GameManager(screen)
        game.run()
    except Exception:
        logging.exception("Game crashed")
        print("\n" + "="*50)
        print("GAME BỊ CRASH! CHI TIẾT LỖI:")
        print("Xem crash.log để biết chi tiết.")
        traceback.print_exc()
        print("="*50 + "\n")
        input("Nhấn Enter để thoát...")
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()