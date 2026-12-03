from collections import deque

from src.settings import HEIGHT, WIDTH


class PlayerBehaviorTracker:
    """Tracks recent player movement and firing patterns."""

    def __init__(self, window_size=180):
        self.samples = deque(maxlen=window_size)
        self.velocity_x = 0.0
        self.velocity_y = 0.0

    def update(self, dx, dy, is_shooting, speed):
        move_x = dx * speed
        move_y = dy * speed
        self.samples.append((move_x, move_y, is_shooting))

        smoothing = 0.25
        self.velocity_x += (move_x - self.velocity_x) * smoothing
        self.velocity_y += (move_y - self.velocity_y) * smoothing

    @property
    def has_observations(self):
        return bool(self.samples)

    @property
    def stationary_ratio(self):
        if not self.samples:
            return 0.0
        stationary = sum(
            1 for move_x, move_y, _ in self.samples
            if abs(move_x) + abs(move_y) < 0.5
        )
        return stationary / len(self.samples)

    @property
    def horizontal_movement_ratio(self):
        moving = [
            (move_x, move_y)
            for move_x, move_y, _ in self.samples
            if abs(move_x) + abs(move_y) >= 0.5
        ]
        if not moving:
            return 0.0
        horizontal = sum(abs(move_x) for move_x, _ in moving)
        total = horizontal + sum(abs(move_y) for _, move_y in moving)
        return horizontal / total if total else 0.0

    @property
    def horizontal_direction(self):
        horizontal_total = sum(move_x for move_x, _, _ in self.samples)
        if horizontal_total > 0:
            return 1
        if horizontal_total < 0:
            return -1
        return 0

    @property
    def shooting_ratio(self):
        if not self.samples:
            return 0.0
        shooting_frames = sum(1 for _, _, shooting in self.samples if shooting)
        return shooting_frames / len(self.samples)

    def predicted_position(self, player, lead_frames):
        center_x = player.rect.centerx + self.velocity_x * lead_frames
        center_y = player.rect.centery + self.velocity_y * lead_frames
        return (
            max(0, min(WIDTH, center_x)),
            max(0, min(HEIGHT, center_y)),
        )
