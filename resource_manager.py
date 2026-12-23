class ResourceManager:
    """ Manages Lighthouse Resources """
    def __init__(self):
        self.oil:     int = 100
        self.max_oil: int = 100
        self.fatigue: int = 0

    # ---------------------------------------------------------------------------- #
    # ----------------------------- Adjusting Methods ---------------------------- #
    # ---------------------------------------------------------------------------- #

    # -------------------------------- Adjust Oil -------------------------------- #
    def adjust_oil(self, amount):
        """ Adjust oil level, can be reduced with a negative amount """
        self.oil = max(0, min(self.max_oil, self.oil + amount))

    # ------------------------------ Adjust Fatigue ------------------------------ #
    def adjust_fatigue(self, amount):
        """ Adjust fatigue, can be reduced with negative amount """
        self.fatigue = max(0, min(100, self.fatigue + amount))

    # ---------------------------------------------------------------------------- #
    # ------------------------------ Upgrade Methods ----------------------------- #
    # ---------------------------------------------------------------------------- #
    def upgrade_oil_tank(self):
        """ Increases the maximum capacity of oil and refills the tank """
        self.max_oil = 130
        self.oil = self.max_oil