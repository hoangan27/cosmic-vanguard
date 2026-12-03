class RunStatistics:
    def __init__(self):
        self.frames_survived = 0
        self.projectiles_fired = 0
        self.damage_received = 0
        self.enemies_defeated = 0
        self.bosses_encountered = 0
        self.bosses_defeated = 0
        self.highest_phase = 1
        self.weapon_usage = {}

    def record_frame(self, phase):
        self.frames_survived += 1
        self.highest_phase = max(self.highest_phase, phase)

    def record_projectiles(self, weapon_type, count):
        if count <= 0:
            return
        self.projectiles_fired += count
        self.weapon_usage[weapon_type] = self.weapon_usage.get(weapon_type, 0) + count

    def record_damage(self, amount):
        self.damage_received += max(0, amount)

    def record_enemy_defeat(self, is_boss):
        if is_boss:
            self.bosses_defeated += 1
        else:
            self.enemies_defeated += 1

    def record_boss_encounter(self):
        self.bosses_encountered += 1

    def to_dict(self, score, fps):
        return {
            "score": score,
            "duration_seconds": round(self.frames_survived / fps, 1),
            "projectiles_fired": self.projectiles_fired,
            "damage_received": self.damage_received,
            "enemies_defeated": self.enemies_defeated,
            "bosses_encountered": self.bosses_encountered,
            "bosses_defeated": self.bosses_defeated,
            "boss_win_rate": round(
                self.bosses_defeated / self.bosses_encountered, 2
            ) if self.bosses_encountered else 0.0,
            "highest_phase": self.highest_phase,
            "weapon_usage": dict(self.weapon_usage),
        }
