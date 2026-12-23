from enum import Enum

# ------------------------------ Enum - Upgrade ------------------------------ #
class Upgrade(Enum):
    BIGGER_OIL_TANK = "bigger oil tank"
    BETTER_LENS     = "better lens"
    WARM_QUARTERS   = "warm quarters"
    STURDY_LAMP     = "sturdy lamp"

# --------------------------------- Constants -------------------------------- #
UPGRADE_DESCRIPTIONS = {
    Upgrade.BIGGER_OIL_TANK: "Increase maximum oil capacity to 130 and fills tank",
    Upgrade.BETTER_LENS:     "Reduces base ship wreck risk by 15%",
    Upgrade.WARM_QUARTERS:   "Increase fatigue recovered with rest to 35",
    Upgrade.STURDY_LAMP:     "Lamp problems are a thing of the past"
}

# -------------------------- Class - UpgradeManager -------------------------- #
class UpgradeManager:
    """ Manages Lighthouse Upgrades """
    def __init__(self):
        self.upgrades: list[Upgrade] = []

    # ---------------------------------------------------------------------------- #
    # ---------------------------------- Methods --------------------------------- #
    # ---------------------------------------------------------------------------- #

    # ------------------------------ Choose Upgrade ------------------------------ #
    def choose_upgrade(self) -> Upgrade:
        """ User chooses an upgrade to be applied going forward """

        # Banner
        print("\n" + "-" * 20)
        print("UPGRADES".center(20))
        print("-" * 20)

        # Displays available upgrades
        # Upgrade is not displayed if it was previously chosen
        options = [up for up in list(Upgrade) if up not in self.upgrades]
        for i, upgrade in enumerate(options, start=1):
            print(f"\n{i}. {upgrade.value.title()}")
            print(UPGRADE_DESCRIPTIONS[upgrade])

        # Collect input
        # Return Upgrade based on player input
        while True:
            try:
                choice = int(input("\nSelect an upgrade: "))
            
                if 1 <= choice <= len(options): 
                    target = options[choice - 1]
                    self.upgrades.append(target)
                    return target
            
                print(f"Selection must be between 1 and {len(options)}")
            
            except ValueError:
                print("Invalid selection.")

    # ------------------------------- Apply Upgrade ------------------------------ #
    def apply_upgrade(self, upgrade, resources):
        """ If upgrade is bigger oil tank apply to lighthouse resources """
        if upgrade == Upgrade.BIGGER_OIL_TANK:
            resources.upgrade_oil_tank()