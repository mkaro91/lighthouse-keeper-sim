import random
import os
import subprocess
from enum import Enum

from config import *

class Weather(Enum):
    CLEAR = "clear"
    CLOUDY = "cloudy"
    STORMY = "stormy"

class Event(Enum):
    FOG_BANK = "fog bank"
    CALM_SEAS = "calm seas"
    SUPPLY_CACHE = "supply cache"
    LAMP_TROUBLE = "lamp trouble"
    STRANDED_SAILOR = "stranded sailor"
    QUIET_NIGHT = "quiet night"

        
class LighthouseGame:
    def __init__(self):
        self.oil = 100
        self.fatigue = 0
        self.ships_saved = 0
        self.ships_wrecked = 0
        self.night = 1

        self.weather = self.generate_weather()
        self.ships_approaching = self.generate_number_of_ships()

        self.ship_wreck_risk = self.calculate_wreck_risk()

        self.ships_saved_tonight = 0
        self.ships_wrecked_tonight = 0

        self.event = None
        self.sailors_saved = 0
        self.sailors_saved_tonight = 0

    # ---------------------------------- Helpers --------------------------------- #
    def _adjust_fatigue(self, amount):
        self.fatigue = max(0, min(100, self.fatigue + amount))

    def _adjust_oil(self, amount):
        self.oil = max(0, min(100, self.oil + amount))

    def _clear_night_stats(self):
        self.ships_saved += self.ships_saved_tonight
        self.ships_saved_tonight = 0

        self.ships_wrecked += self.ships_wrecked_tonight
        self.ships_wrecked_tonight = 0

        self.sailors_saved += self.sailors_saved_tonight
        self.sailors_saved_tonight = 0

    def _event_title(self):
        return self.event.value.title()


    # -------------------------------- Generators -------------------------------- #
    def generate_weather(self):
        """ Generate a weather condition Clear - 60%, Cloudy - 30%, Storm - 10%"""
        weather_list = list(Weather)

        # Storms appear more frequently as the night count increases
        if 1 <= self.night <= 10: return random.choices(weather_list, weights=[0.6, 0.3, 0.1])[0]
        elif 11 <= self.night <= 20: return random.choices(weather_list, weights=[0.45, 0.35, 0.2])[0]
        else: return random.choices(weather_list, weights=[0.3, 0.35, 0.35])[0]

    def generate_number_of_ships(self):
        """ Generate a random number of ships between 0 and 3 """

        # Number of potential ships is determined by weather - fewer ships in stormy weather
        match self.weather:
            case Weather.CLEAR: return random.randint(2, 4)
            case Weather.CLOUDY: return random.randint(1, 3)
            case Weather.STORMY: return random.randint(1, 2)

    # -------------------------------- Calculators ------------------------------- #
    def calculate_wreck_risk(self):
        match self.weather:
            case Weather.CLEAR: wreck_risk = CLEAR_WRECK_RISK
            case Weather.CLOUDY: wreck_risk = CLOUDY_WRECK_RISK
            case Weather.STORMY: wreck_risk = STORMY_WRECK_RISK

        # Fatigue over 70 is considered high and multiplies risk by 1.5x
        if self.fatigue > HIGH_FATIGUE_THRESHOLD:
            wreck_risk *= HIGH_FATIGUE_RISK_MULTIPLIER

        return wreck_risk

    # ------------------------------ Night Functions ----------------------------- #
    def run_night(self):
        for _ in range(self.ships_approaching):
            if random.random() < self.ship_wreck_risk:
                self.ships_wrecked_tonight += 1
            else:
                self.ships_saved_tonight += 1

    def advance_night(self):
        """ Advance night """
        self.night += 1

        self._clear_night_stats()
        self.weather = self.generate_weather()
        self.ships_approaching = self.generate_number_of_ships()
        self.ship_wreck_risk = self.calculate_wreck_risk()

        if self.night > 3:
            self.event = self.generate_event()
            self.apply_event()

    def delivery_boat(self):
        # Delivery boat only attempts deliver every 10 nights
        if not self.night % 10 == 0: return False, "No sign of the delivery boat."

        # Delivery boat can only deliver if not ship wrecks occured that night
        if self.ships_wrecked_tonight != 0: return False, "Delivery boat was ship wrecked."

        self.oil = min(100, self.oil + DELIVERY_OIL_BONUS)
        return True, f"Delivery boat brought {DELIVERY_OIL_BONUS} oil."

    # ------------------------------ Player Actions ------------------------------ #
    def bright_lamp(self):
        required_oil = 8
        fatigue_penalty = 12

        if self.oil < required_oil: return False, "You don't have enough oil."

        self._adjust_oil(-required_oil)
        self._adjust_fatigue(fatigue_penalty)

        self.ship_wreck_risk *= BRIGHT_LAMP_RISK_MULTIPLIER
        return True, "You brighten the lamp."

    def normal_watch(self):
        required_oil = 5
        fatigue_penalty = 8

        if self.oil < required_oil: return False, "You don't have enough oil."

        self._adjust_oil(-required_oil)
        self._adjust_fatigue(fatigue_penalty)
        return True, "You run a normal watch."

    def dim_lamp(self):
        required_oil = 5
        
        if self.oil < required_oil: return False, "You don't have enough oil."

        self._adjust_oil(-required_oil)
        self._adjust_fatigue(-REST_RECOVERY)

        self.ship_wreck_risk *= DIM_LAMP_RISK_MULTIPLIER
        return True, "You dimmed the lamp and took a rest."

    def signal_ships(self):
        required_oil = 4
        fatigue_penalty = 15

        if self.oil < required_oil: return False, "You don't have enough oil."

        self._adjust_oil(-required_oil)
        self._adjust_fatigue(fatigue_penalty)

        self.ship_wreck_risk *= SIGNAL_SHIPS_RISK_MULTIPLIER
        return True, "You signaled the ships."

    # ---------------------------------- Events ---------------------------------- #
    def generate_event(self):
        if random.random() < EVENT_CHANCE:
            return random.choice(list(Event))
        return None

    def apply_event(self):
        if self.event == None: return

        match self.event:
            case Event.FOG_BANK:
                self.ship_wreck_risk *= FOG_BANK_RISK_MULTIPLIER
            case Event.CALM_SEAS:
                self.ship_wreck_risk *= CALM_SEAS_RISK_MULTIPLIER
            case Event.SUPPLY_CACHE:
                self._adjust_oil(SUPPLY_CACHE_OIL_BONUS)
            case Event.LAMP_TROUBLE:
                if self.oil > LAMP_TROUBLE_OIL_COST:
                    self._adjust_oil(-LAMP_TROUBLE_OIL_COST)
                else:
                    self.ship_wreck_risk *= LAMP_TROUBLE_RISK_MULTIPLIER
            case Event.STRANDED_SAILOR:
                self.sailors_saved_tonight += 1
                self._adjust_fatigue(STRANDED_SAILOR_FATIGUE_COST)
            case Event.QUIET_NIGHT:
                self._adjust_fatigue(-QUIET_NIGHT_FATIGUE_RECOVERY)


    # ----------------------------- Display Functions ---------------------------- #
    def display_night_information(self, border_length=40):
        """ Display night information """
        print("\n" + "=" * border_length)
        print("LIGHTHOUSE KEEPER SIMULATOR".center(border_length))
        print("=" * border_length)
    
        print(f"\nNight: {self.night}/30")
        print("Weather:", self.weather.value.title())
        print("Ships Approaching:", self.ships_approaching)
    
        print("\n" + "-" * border_length)
        print("Oil:", self.oil)
        print("Fatigue:", self.fatigue)
        print("Ships Saved:", self.ships_saved)
        print("Ships Wrecked:", self.ships_wrecked)
        print("-" * border_length)

        self.display_event()

    def display_event(self):
        if self.event == None:
            print("Event: None")
            return

        match self.event:
            case Event.FOG_BANK:
                print("Event:", self._event_title())
                print("A thick fog rolls in reducing visibility.")
                print("Ship wreck risk increased.")

            case Event.CALM_SEAS:
                print("Event:", self._event_title())
                print("The seas go silent and smooth.")
                print("Ship wreck risk reduced.")

            case Event.SUPPLY_CACHE:
                print("Event:", self._event_title())
                print("A supply cache washes onto shore.")
                print("It contained some extra oil!")

            case Event.LAMP_TROUBLE:
                print("Event:", self._event_title())
                print("The lamp starts to flicker and go dim.")

                if self.oil > LAMP_TROUBLE_OIL_COST:
                    print("Some extra oil helps the lamp regain power.")
                else:
                    print("The light remains dim increasing ship wreck risk.")

            case Event.STRANDED_SAILOR:
                print("Event:", self._event_title())
                print("Cries for help can be heard from the water.")
                print("After a daring rescue the stranded sailor is pulled aboard.")

            case Event.QUIET_NIGHT:
                print("Event:", self._event_title())
                print("A relaxing night helps with rest.")

    
def main():
    game = LighthouseGame()
    clear_command = 'cls' if os.name == 'nt' else 'clear'

    while True:
        game.display_night_information()

        print("\nWhat will you do tonight?")

        print("\n1. Bright Lamp")
        print("2. Normal Watch")
        print("3. Dim Light and Rest")
        print("4. Signal Ships")
        print("0. Quit")

        choice = input("\n> ").strip()

        match choice:
            case "0": break

            case "1":
                result, msg = game.bright_lamp()
                print(msg)
                if not result: continue

            case "2":
                result, msg = game.normal_watch()
                print(msg)
                if not result: continue

            case "3":
                result, msg = game.dim_lamp()
                print(msg)
                if not result: continue

            case "4":
                result, msg = game.signal_ships()
                print(msg)
                if not result: continue 

            case _:
                print("\nInvalid Selection.")
                continue

        if game.fatigue == 100:
            print("You collapsed from fatigue.")
            print("GAME OVER")
            break

        if game.oil == 0:
            print("You have run out of oil and the lamp has gone out.")
            print("GAME OVER")
            break

        # Loops through each ship generating a random roll between 0 and 1
        # Compares it to ship wreck risk and updates ships saved or ships wrecked
        game.run_night()
        _, msg = game.delivery_boat()

        # Display night results
        print("\n" + "=" * 25)
        print("NIGHT STATS".center(25))
        print("=" * 25)
        print("Ships Passed:", game.ships_saved_tonight)
        print("Ships Wrecked:", game.ships_wrecked_tonight)
        print("Delivery:", msg)

        if game.sailors_saved_tonight:
            print("1 Sailor Saved Tonight!")

        game.advance_night()

        # Pause for player confirmation before continuing
        input("")
        subprocess.run(clear_command, shell=True)

        if game.night == 31:
            final_score = game.ships_saved - (3 * game.ships_wrecked) + (5 * game.sailors_saved)

            print("You guided ships for a full month and your replacement has arrived.")
            print("YOU WIN!")

            print("\n" + "=" * 40)
            print("FINAL STATS".center(40))
            print("=" * 40)
            print("Total Ships Saved:", game.ships_saved)
            print("Total Ship Wrecks:", game.ships_wrecked)
            print("Final Score:", final_score)
            break

if __name__ == "__main__":
    main()