import random


class BossAI:
    """Chọn kỹ năng boss dựa trên trạng thái hiện tại của trận đấu."""

    def __init__(self, rng=None):
        self.rng = rng or random
        self.last_skill = None

    def choose_skill(self, boss_hp_ratio, player_hp_ratio, distance,
                     minion_count=0, player_bullet_count=0,
                     player_behavior=None):
        scores = {
            "SPREAD": 1.0,
            "RADIAL": 1.0,
            "SUMMON": 1.0,
            "LASER": 1.0,
            "BARRAGE": 1.0,
        }

        if distance < 300:
            scores["RADIAL"] += 4.0
            scores["LASER"] += 3.0
            scores["SPREAD"] += 1.0
        elif distance > 500:
            scores["SPREAD"] += 4.0
            scores["BARRAGE"] += 3.0
            scores["SUMMON"] += 1.0

        if boss_hp_ratio < 0.35:
            scores["SUMMON"] += 3.0
            scores["BARRAGE"] += 3.0
            scores["RADIAL"] += 2.0

        if player_hp_ratio < 0.35:
            scores["RADIAL"] += 4.0
            scores["LASER"] += 3.0
            scores["SPREAD"] += 2.0

        if minion_count >= 4:
            scores["SUMMON"] -= 4.0
        elif minion_count <= 1:
            scores["SUMMON"] += 1.0

        if player_bullet_count >= 20:
            scores["RADIAL"] += 2.0
            scores["LASER"] += 2.0
            scores["SPREAD"] -= 1.0
        elif player_bullet_count <= 5:
            scores["BARRAGE"] += 1.5

        if player_behavior and player_behavior.has_observations:
            if player_behavior.stationary_ratio >= 0.45:
                scores["RADIAL"] += 2.0
                scores["BARRAGE"] += 1.0

            if player_behavior.horizontal_movement_ratio >= 0.65:
                scores["LASER"] += 3.0
                scores["SPREAD"] += 1.5

            if player_behavior.shooting_ratio >= 0.5:
                scores["SUMMON"] += 2.0
                scores["BARRAGE"] += 1.0

        if self.last_skill:
            scores[self.last_skill] -= 0.5

        self.last_skill = max(scores, key=scores.get)
        return self.last_skill
