import random
import os
import subprocess

from enum import Enum

from config import *
from event import Event, EventType, EventManager
from high_scores import HighScoreManager
from keeper_log import KeeperLog
from resource_manager import ResourceManager
from stat_manager import StatManager
from upgrades import Upgrade, UpgradeManager

class Weather(Enum):
    CLEAR = "clear"
    CLOUDY = "cloudy"
    STORMY = "stormy"

class LightDirection(Enum):
    NORTH = "north rocks"
    SOUTH = "south channel"
        
class LighthouseGame:
    def __init__(self):
        self.resources      = ResourceManager()
        self.stats          = StatManager()
        self.event_manager  = EventManager()
        self.upgrades       = UpgradeManager()

        self.north_ships = 0
        self.south_ships = 0

        self.weather            = self.generate_weather()
        self.ships_approaching  = self.generate_number_of_ships()
        self.ship_wreck_risk    = self.calculate_wreck_risk()

        self.light_direction = LightDirection.NORTH

        self.ships_signaled = False

        self.keeper_log = KeeperLog()
        self.high_score_manager = HighScoreManager()

    # ------------------------------ Private Helpers ----------------------------- #
    def _night_in_range(self, low: int, high: int) -> bool:
        """ Returns whether current night is within specified range """
        return low <= self.stats.night <= high

    def _successful_action(self, action) -> bool:
        """ Runs an action, displays message, and returns whether action was successful """
        result, msg = action()
        print(msg)
        return result

    # ---------------------------------------------------------------------------- #
    # ---------------------------------- Helpers --------------------------------- #
    # ---------------------------------------------------------------------------- #

    # --------------------------------- Too Tired -------------------------------- #
    def too_tired(self) -> bool:
        """ True if fatigue is at 100 """
        return self.resources.fatigue == 100

    # -------------------------------- Out of Oil -------------------------------- #
    def out_of_oil(self) -> bool:
        """ True if oil is at 0 """
        return self.resources.oil == 0

    # ---------------------------- Night Limit Reached --------------------------- #
    def night_limit_reached(self) -> bool:
        """ True if current night is greater than 30 """
        return self.stats.over_night_limit()

    # ------------------------------ Events Possible ----------------------------- #
    def events_possible(self) -> bool:
        """ True if current night is greater than night 3 """
        return self.stats.night > 3

    # --------------------------------- Game Over -------------------------------- #
    def game_over(self, line: str):
        """ Calculates final score and runs game over text """
        self.stats.calculate_final_score()

        print(line)
        print("GAME OVER!")

    # ------------------------------ Save High Score ----------------------------- #
    def save_high_score(self):
        """ Save the completed run to the leaderboard """
        self.high_score_manager.add_score(stats=self.stats, upgrades=self.upgrades.upgrades)


    # ---------------------------------------------------------------------------- #
    # -------------------------------- Generators -------------------------------- #
    # ---------------------------------------------------------------------------- #

    # ----------------------------- Generate Weather ----------------------------- #
    def generate_weather(self):
        """ Generate a weather condition """
        weather_list = list(Weather)

        # Storms appear more frequently as the night count increases
        if self._night_in_range(1, 10):     return random.choices(weather_list, weights=EARLY_WEATHER_WEIGHTS)[0]
        elif self._night_in_range(11, 20):  return random.choices(weather_list, weights=MID_WEATHER_WEIGHTS)[0]
        elif self._night_in_range(21, 30):  return random.choices(weather_list, weights=LATE_WEATHER_WEIGHTS)[0]

    # ------------------------- Generate Number of Ships ------------------------- #
    def generate_number_of_ships(self):
        """ Generate a random number of ships based on current weather """

        # Number of potential ships is determined by weather - fewer ships in stormy weather
        match self.weather:
            case Weather.CLEAR: ships_approaching = random.randint(2, 4)
            case Weather.CLOUDY: ships_approaching = random.randint(1, 3)
            case Weather.STORMY: ships_approaching = random.randint(1, 2)

        for _ in range(ships_approaching):
            match random.random() < 0.5:
                case True: self.north_ships += 1
                case False: self.south_ships += 1

        return ships_approaching


    # ---------------------------------------------------------------------------- #
    # -------------------------------- Calculators ------------------------------- #
    # ---------------------------------------------------------------------------- #
    
    # --------------------------- Calculate Wreck Risk --------------------------- #
    def calculate_wreck_risk(self) -> float:
        """ Calculate base wreck risk based on weather, fatigue, and upgrades """
        match self.weather:
            case Weather.CLEAR: wreck_risk = CLEAR_WRECK_RISK
            case Weather.CLOUDY: wreck_risk = CLOUDY_WRECK_RISK
            case Weather.STORMY: wreck_risk = STORMY_WRECK_RISK

        # Fatigue over 70 is considered high and multiplies risk by 1.5x
        if self.resources.fatigue > HIGH_FATIGUE_THRESHOLD:
            wreck_risk *= HIGH_FATIGUE_RISK_MULTIPLIER

        # Better Lens Upgrade reduces base risk by 15%
        if Upgrade.BETTER_LENS in self.upgrades.upgrades:
            wreck_risk *= BETTER_LENS_MULTIPLIER

        return wreck_risk

    # ---------------------------------------------------------------------------- #
    # ------------------------------ Night Functions ----------------------------- #
    # ---------------------------------------------------------------------------- #

    # --------------------------------- Run Night -------------------------------- #
    def run_night(self):
        """ Process ships based on which coastline sector is illuminated """

        # determine risk for each sector
        north_risk = self.ship_wreck_risk
        south_risk = self.ship_wreck_risk

        if not self.ships_signaled:
            match self.light_direction:
                case LightDirection.NORTH: south_risk *= 2
                case LightDirection.SOUTH: north_risk *= 2

        # Process North Ships
        for _ in range(self.north_ships):
            match random.random() < north_risk:
                case True: self.stats.ship_wrecked()
                case False: self.stats.ship_saved()

        # Process South Ships
        for _ in range(self.south_ships):
            match random.random() < south_risk:
                case True: self.stats.ship_wrecked()
                case False: self.stats.ship_saved()

    # ------------------------------- Advance Night ------------------------------ #
    def advance_night(self, msg: str):
        """ Advance night """

        # Nightly Stat Changes
        self.stats.advance_night(msg)

        self.ships_signaled = False
        self.north_ships = 0
        self.south_ships = 0

        # Generate New Weather, Number of Approaching Ships, and Ship Wreck Risk
        self.weather = self.generate_weather()
        self.ships_approaching = self.generate_number_of_ships()
        self.ship_wreck_risk = self.calculate_wreck_risk()

        # Generate an event if event is possible
        # Event is possible if night is greater than night 3
        if self.events_possible():
            event_type = random.choice(list(EventType))
            self.event_manager.generate_event(event_type)
            self.apply_event()

        
    # ------------------------------- Delivery Boat ------------------------------ #
    def delivery_boat(self) -> tuple[bool, str]:
        """ Delivery boat delivers oil every 10 nights """

        # Delivery boat only attempts deliver every 10 nights
        if not self.stats.is_delivery_night: return False, "No sign of the delivery boat."

        # Delivery boat can only deliver if not ship wrecks occured that night
        if self.stats.ships_wrecked_tonight != 0: return False, "Delivery boat was ship wrecked."

        self.resources.adjust_oil(DELIVERY_OIL_BONUS)
        return True, f"Delivery boat brought {DELIVERY_OIL_BONUS} oil."

    # ---------------------------------------------------------------------------- #
    # ------------------------------ Player Actions ------------------------------ #
    # ---------------------------------------------------------------------------- #

    # -------------------------- Change Light Direction -------------------------- #
    def change_light_direction(self) -> str:
        """ Change where the light is pointed """
        match self.light_direction:
            case LightDirection.NORTH: self.light_direction = LightDirection.SOUTH
            case LightDirection.SOUTH: self.light_direction = LightDirection.NORTH

        return f"Light is now facing {self.light_direction.value.title()}"

    # -------------------------------- Bright Lamp ------------------------------- #
    def bright_lamp(self) -> tuple[bool, str]:
        """ Brighten the lamp reducing ship wreck risk """
        
        # Required Resources
        required_oil = 8
        fatigue_penalty = 12

        # Check Oil Level
        if self.resources.oil < required_oil: return False, "You don't have enough oil."

        # Adjust Resources
        self.resources.adjust_oil(-required_oil)
        self.resources.adjust_fatigue(fatigue_penalty)

        # Adjust Ship Wreck Risk
        self.ship_wreck_risk *= BRIGHT_LAMP_RISK_MULTIPLIER
        return True, "You brighten the lamp."

    # ------------------------------- Normal Watch ------------------------------- #
    def normal_watch(self) -> tuple[bool, str]:
        """ Run a normal watch """

        # Required Resources
        required_oil = 5
        fatigue_penalty = 8

        # Check Oil Level
        if self.resources.oil < required_oil: return False, "You don't have enough oil."

        # Adjust Resources
        self.resources.adjust_oil(-required_oil)
        self.resources.adjust_fatigue(fatigue_penalty)
        return True, "You run a normal watch."

    # --------------------------------- Dim Lamp --------------------------------- #
    def dim_lamp(self) -> tuple[bool, str]:
        """ Dim the lamp and get some rest """

        # Required Resources
        required_oil = 5

        # Check Oil Level
        if self.resources.oil < required_oil: return False, "You don't have enough oil."

        # Adjust Resources
        self.resources.adjust_oil(-required_oil)

        recovery = -WARM_REST_RECOVERY if Upgrade.WARM_QUARTERS in self.upgrades.upgrades else -REST_RECOVERY
        self.resources.adjust_fatigue(recovery)

        # Adjust Ship Wreck Risk
        self.ship_wreck_risk *= DIM_LAMP_RISK_MULTIPLIER
        return True, "You dimmed the lamp and took a rest."

    # -------------------------------- Signal Ship ------------------------------- #
    def signal_ships(self) -> tuple[bool, str]:
        """ Signal ships reducing ship wreck risk """

        # Required Resources
        required_oil = 4
        fatigue_penalty = 15

        # Check Oil Level
        if self.resources.oil < required_oil: return False, "You don't have enough oil."

        # Adjust Resources
        self.resources.adjust_oil(-required_oil)
        self.resources.adjust_fatigue(fatigue_penalty)

        # Adjust Ship Wreck Risk
        self.ship_wreck_risk *= SIGNAL_SHIPS_RISK_MULTIPLIER
        self.ships_signaled = True
        return True, "You signaled the ships."

    # ---------------------------------------------------------------------------- #
    # ---------------------------------- Events ---------------------------------- #
    # ---------------------------------------------------------------------------- #

    # -------------------------------- Apply Event ------------------------------- #
    def apply_event(self):
        # This method only applies to Passive events
        # Player has no choice in the application of these effects
        if not self.event_manager.current_event_is_passive: return

        match self.event_manager.event:
            # Fog Bank
            # Increased Ship Wreck Risk
            case Event.FOG_BANK:
                self.ship_wreck_risk *= FOG_BANK_RISK_MULTIPLIER

            # Calm Seas
            # Decreased Ship Wreck Risk
            case Event.CALM_SEAS:
                self.ship_wreck_risk *= CALM_SEAS_RISK_MULTIPLIER

            # Supply Cache
            # Bonus Resources
            case Event.SUPPLY_CACHE:
                self.resources.adjust_oil(SUPPLY_CACHE_OIL_BONUS)

            # Lamp Trouble
            # Loss of Oil or Increased Ship Wreck Risk
            # Can Be Prevented With Sturdy Lamp Upgrade
            case Event.LAMP_TROUBLE:
                if Upgrade.STURDY_LAMP in self.upgrades.upgrades: return

                match self.resources.oil > LAMP_TROUBLE_OIL_COST:
                    case True: self.resources.adjust_oil(-LAMP_TROUBLE_OIL_COST)
                    case False: self.ship_wreck_risk *= LAMP_TROUBLE_RISK_MULTIPLIER

            # Stranded Sailor
            # Loss of Fatigue but Gain 1 Sailor Saved
            case Event.STRANDED_SAILOR:
                self.stats.save_sailors()
                self.resources.adjust_fatigue(STRANDED_SAILOR_FATIGUE_COST)

            # Quiet Night
            # Reduce Fatigue
            case Event.QUIET_NIGHT:
                self.resources.adjust_fatigue(-QUIET_NIGHT_FATIGUE_RECOVERY)

    # ---------------------------- Apply Choice Event ---------------------------- #
    def apply_choice_event(self, choice: str):
        # This method only applies to choice events
        # Effects depend on player choice of action
        if not self.event_manager.current_event_is_choice: return

        match self.event_manager.event:
            # Standed Fishing Boat
            case Event.STRANDED_FISHING_BOAT:
                match choice:
                    # Option 1 - Help the Fishermen
                    # Cost: 15 Oil
                    # Reward: +2 Sailors Saved
                    case "1":
                        self.resources.adjust_oil(-15)
                        self.stats.save_sailors(2)

                    # Option 2 - Let Them Figure It Out
                    # Cost: None
                    # Reward: None
                    case _: pass

            # Failing Bell
            case Event.FAILING_BELL:
                match choice:
                    # Option 1 - Ring the Bell Manually
                    # Cost: 10 Fatigue
                    # Reward: Reduced Ship Wreck Risk
                    case "1":
                        self.resources.adjust_fatigue(10)
                        self.ship_wreck_risk *= FAILING_BELL_RISK_REDUCTION

                    # Option 2 - Risk not Having the Bell Tonight
                    # Cost: None
                    # Reward: Increased Ship Wreck Risk
                    case "2":
                        self.ship_wreck_risk *= FAILING_BELL_RISK_INCREASE

            # Damaged Supply Crate
            # Future - Make this sometimes contain useful resource and sometimes nothing
            case Event.DAMAGED_SUPPLY_CRATE:
                match choice:
                    # Option 1 - Search the Crate
                    # Cost: 10 Fatigue
                    # Reward: 15 Oil
                    case "1":
                        self.resources.adjust_oil(15)
                        self.resources.adjust_fatigue(10)

                    # Option 2 - Ignore the Crate
                    # Cost: None
                    # Reward: None
                    case _: pass

            # Distress Signal
            case Event.DISTRESS_SIGNAL:
                match choice:
                    # Option 1 - Respond to Distress Signal
                    # Cost: 10 Oil and 8 Fatigue
                    # Reward: +2 Sailors Saved and Reduced Ship Wreck Risk
                    case "1":
                        self.resources.adjust_oil(-10)
                        self.resources.adjust_fatigue(8)
                        self.ship_wreck_risk *= DISTRESS_SIGNAL_RISK_REDUCTION
                        self.stats.save_sailors(2)

                    # Option 2: Ignore Distress Call
                    # Cost: None
                    # Reward: Increased Ship Wreck Risk
                    case "2":
                        self.ship_wreck_risk *= DISTRESS_SIGNAL_RISK_INCREASE

    # ---------------------------------------------------------------------------- #
    # ----------------------------- Display Functions ---------------------------- #
    # ---------------------------------------------------------------------------- #
    def display_night_information(self, border_length=40):
        """ Display night information """
        print("\n" + "=" * border_length)
        print("LIGHTHOUSE KEEPER SIMULATOR".center(border_length))
        print("=" * border_length)
    
        print(f"\nNight: {self.stats.night}/30")
        print("Weather:", self.weather.value.title())

        print("\n" + "-" * border_length)
        print("Ships Approaching:", self.ships_approaching)
        print("Ships Approaching From North:", self.north_ships)
        print("Ships Approaching From South:", self.south_ships)
        print("Light Direction:", self.light_direction.value.title())
    
        print("\n" + "-" * border_length)
        print("Oil:", self.resources.oil)
        print("Fatigue:", self.resources.fatigue)
        print("Ships Saved:", self.stats.ships_saved)
        print("Ships Wrecked:", self.stats.ships_wrecked)
        print("-" * border_length)

        self.event_manager.display_event(oil_supply=self.resources.oil, has_sturdy_lamp=Upgrade.STURDY_LAMP in self.upgrades.upgrades)

    # ---------------------------------------------------------------------------- #
    # ------------------------------------ Run ----------------------------------- #
    # ---------------------------------------------------------------------------- #
    def run(self):
        clear_command = 'cls' if os.name == 'nt' else 'clear'

        while True:
            # Display current night's information
            self.display_night_information()

            # If current event is choice event run it
            # Outcome of choice event depends on player choice
            if self.event_manager.current_event_is_choice:
                choice = self.event_manager.handle_event_choice()
                self.apply_choice_event(choice)
                self.event_manager.display_choice_event_result(choice)

            while True:
                # Display Menu
                print("\nWhat will you do tonight?")
                print("Light Direction:", self.light_direction.value.title())

                print("\n1. Bright Lamp")
                print("2. Normal Watch")
                print("3. Dim Light and Rest")
                print("4. Signal Ships")
                print("5. Change Light Direction")
                print("0. Quit")

                # Collect and Run Choice
                choice = input("\n> ").strip()

                match choice:
                    case "0": break

                    # Bright Lamp
                    case "1":
                        if not self._successful_action(self.bright_lamp): continue

                    # Normal Watch
                    case "2":
                        if not self._successful_action(self.normal_watch): continue

                    # Dim Light and Rest
                    case "3":
                        if not self._successful_action(self.dim_lamp): continue

                    # Signal Ships
                    case "4":
                        if not self._successful_action(self.signal_ships): continue

                    # Change Light Direction
                    case "5":
                        print(self.change_light_direction())
                        continue

                    # Invalid
                    case _:
                        print("\nInvalid Selection.")
                        continue

                # Loops through each ship generating a random roll between 0 and 1
                # Compares it to ship wreck risk and updates ships saved or ships wrecked
                self.run_night()
                delivery, msg = self.delivery_boat()

                # Add the nightly log to the keeper log
                # Display the log
                log = self.keeper_log.generate_entry(self.weather, self.stats.ships_saved_tonight, self.stats.ships_wrecked_tonight, self.event_manager.event)
                self.keeper_log.add_entry(self.stats.night, log)

                print("\n" + "-"* 20)
                print("Keepers Log".center(20))
                print("-" * 20)
                print(log)


                # If a delivery ship arrives player can select an upgrade
                # Upgrades are free but limited to 2 maximum per game
                # If the delivery ship doesn't arrive due to ship wreck no upgrade is available
                if delivery:
                    upgrade = self.upgrades.choose_upgrade()
                    self.upgrades.apply_upgrade(upgrade=upgrade, resources=self.resources)

                # Advance Night
                self.advance_night(msg)

                # Pause for player confirmation before continuing
                input("")
                subprocess.run(clear_command, shell=True)
                break

            # End Game
            
            # Player Quit
            if choice == "0": 
                break

            # Losing Condition - Fatigue hits 100
            if self.too_tired():
                self.game_over("You collapsed from fatigue.")
                self.save_high_score()
                self.high_score_manager.display_scores()
                break

            # Losing Condition - Run Out of Oil
            if self.out_of_oil():
                self.game_over("You have run out of oil and the lamp has gone out.")
                self.save_high_score()
                self.high_score_manager.display_scores()
                break
            
            # Player completed 30 nights within hitting a failure condition
            if self.night_limit_reached():
                self.stats.calculate_final_score()
                self.stats.display_final_stats()
                self.save_high_score()
                self.high_score_manager.display_scores()
                break

        self.keeper_log.save()
        print("\nYour keeper's log has been saved.")

if __name__ == "__main__":
    LighthouseGame().run()