class StatManager:
    """ Manages Lighthouse Stats """
    def __init__(self):
        self.night: int = 1

        self.ships_saved:   int  = 0
        self.ships_wrecked: int  = 0
        self.sailors_saved: int  = 0

        self.ships_saved_tonight:   int = 0
        self.ships_wrecked_tonight: int = 0
        self.sailors_saved_tonight: int = 0

        self.final_score: int = 0

    # ---------------------------------------------------------------------------- #
    # -------------------------------- Properties -------------------------------- #
    # ---------------------------------------------------------------------------- #
    @property
    def is_delivery_night(self):
        return self.night % 10 == 0

    # ---------------------------------------------------------------------------- #
    # ---------------------------------- Methods --------------------------------- #
    # ---------------------------------------------------------------------------- #

    # --------------------------- Calculate Final Score -------------------------- #
    def calculate_final_score(self):
        """ Calculates the player's final score """
        self.final_score = self.ships_saved - (3 * self.ships_wrecked) + (5 * self.sailors_saved)

    # ----------------------------- Over Night Limit ----------------------------- #
    def over_night_limit(self):
        """ True if current night is greater than night 30 """
        return self.night > 30

    # ---------------------------------------------------------------------------- #
    # ------------------------------- Night Methods ------------------------------ #
    # ---------------------------------------------------------------------------- #

    # ----------------------------- Clear Night Stats ---------------------------- #
    def clear_night_stats(self):
        """ Transfer night stats to total stats and clear night stats """

        # Ships Saved
        self.ships_saved += self.ships_saved_tonight
        self.ships_saved_tonight = 0

        # Ships Wrecked
        self.ships_wrecked += self.ships_wrecked_tonight
        self.ships_wrecked_tonight = 0

        # Sailors Saved
        self.sailors_saved += self.sailors_saved_tonight
        self.sailors_saved_tonight = 0

    # ------------------------------- Advance Night ------------------------------ #
    def advance_night(self, msg):
        """ Display stats, advance night, clear stats """
        self.display_night_stats(msg)

        self.night += 1
        self.clear_night_stats()

    # ---------------------------------------------------------------------------- #
    # ----------------------------- Adjusting Methods ---------------------------- #
    # ---------------------------------------------------------------------------- #

    # ------------------------------- Ship Wrecked ------------------------------- #
    def ship_wrecked(self):
        """ Increase number of ships wrecked tonight by 1"""
        self.ships_wrecked_tonight += 1

    # -------------------------------- Ship Saved -------------------------------- #
    def ship_saved(self):
        """ Increase number of ships saved tonight by 1 """
        self.ships_saved_tonight += 1

    # ------------------------------- Save Sailors ------------------------------- #
    def save_sailors(self, num_sailors=1):
        """ Increase number of sailors saved tonight by provided amount """
        self.sailors_saved_tonight += num_sailors

    # ---------------------------------------------------------------------------- #
    # ------------------------------ Display Methods ----------------------------- #
    # ---------------------------------------------------------------------------- #

    # ---------------------------- Display Night Stats --------------------------- #
    def display_night_stats(self, msg: str):
        """ Display stats for previous night """
        print("\n" + "=" * 25)
        print("NIGHT STATS".center(25))
        print("=" * 25)
        print("Ships Passed:", self.ships_saved_tonight)
        print("Ships Wrecked:", self.ships_wrecked_tonight)
        print("Delivery:", msg)

        if self.sailors_saved_tonight:
            print(f"{self.sailors_saved_tonight} Sailor(s) Saved Tonight!")

    # ---------------------------- Display Final Stats --------------------------- #
    def display_final_stats(self):
        """ Display final game stats """
        print("You guided ships for a full month and your replacement has arrived.")
        print("YOU WIN!")

        print("\n" + "=" * 40)
        print("FINAL STATS".center(40))
        print("=" * 40)
        print("Total Ships Saved:", self.ships_saved)
        print("Total Ship Wrecks:", self.ships_wrecked)
        print("Sailors Saved:", self.sailors_saved)
        print("Final Score:", self.final_score)