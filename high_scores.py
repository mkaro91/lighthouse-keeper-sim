import os
import json
from datetime import datetime

class HighScoreManager:
    """ Manages Lighthouse Highscores """
    def __init__(self, filename="high_scores.json"):
        self.filename = filename
        self.scores = []
        self.load_scores()

    def load_scores(self):
        """ Load saved high scores from JSON """
        if not os.path.exists(self.filename):
            self.scores = []
            return

        with open(self.filename, "r", encoding="utf-8") as file:
            self.scores = json.load(file)

    def add_score(self, stats, upgrades):
        """ Add a completed run to the leaderboard """
        record = {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "score": stats.final_score,
            "ships_saved": stats.ships_saved,
            "ships_wrecked": stats.ships_wrecked,
            "upgrades": [upgrade.value for upgrade in upgrades]
        }

        self.scores.append(record)
        self.scores.sort(key=lambda x: x["score"], reverse=True)
        self.scores = self.scores[:5]

        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(self.scores, file, indent=4)

    def display_scores(self):
        print("\n" + "-" * 20)
        print("High Scores".center(20))
        print("-" * 20)

        if not self.scores:
            print("\nNo high scores yet.")
            return

        for rank, score in enumerate(self.scores, start=1):
            print(f"\n#{rank}")
            print("Date:", score['date'])
            print("Score:", score['score'])
            print("Ships Saved:", score['ships_saved'])
            print("Ships Wrecked:", score['ships_wrecked'])
            print("Upgrades:", ', '.join(score['upgrades']) if score['upgrades'] else "None")