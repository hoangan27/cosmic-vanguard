from src.settings import STATE_MENU, STATE_PLAYING, STATE_PAUSED

class StateManager:
    def __init__(self):
        self.current_state = STATE_MENU

    def change_state(self, new_state):
        self.current_state = new_state

    def toggle_pause(self):
        if self.current_state == STATE_PLAYING:
            self.change_state(STATE_PAUSED)
        elif self.current_state == STATE_PAUSED:
            self.change_state(STATE_PLAYING)