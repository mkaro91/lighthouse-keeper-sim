import random

from enum import Enum

class Weather(Enum):
    CLEAR = "clear"
    CLOUDY = "cloudy"
    STORMY = "stormy"

        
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

    # ---------------------------------- Helpers --------------------------------- #
    def _adjust_fatigue(self, amount):
        self.fatigue = max(0, min(100, self.fatigue + amount))

    def _clear_night_stats(self):
        self.ships_saved += self.ships_saved_tonight
        self.ships_saved_tonight = 0

        self.ships_wrecked += self.ships_wrecked_tonight
        self.ships_wrecked_tonight = 0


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
            case Weather.CLEAR: return random.randint(1, 3)
            case Weather.CLOUDY: return random.randint(0, 2)
            case Weather.STORMY: return random.randint(0, 1)

    # -------------------------------- Calculators ------------------------------- #
    def calculate_wreck_risk(self):
        match self.weather:
            case Weather.CLEAR: wreck_risk = 0.01
            case Weather.CLOUDY: wreck_risk = 0.05
            case Weather.STORMY: wreck_risk = 0.18

        # Fatigue over 70 is considered high and multiplies risk by 1.5x
        if self.fatigue > 70:
            wreck_risk *= 1.5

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

    def delivery_boat(self):
        if not self.night % 10 == 0: return False, "No sign of the delivery boat."
        if self.ships_wrecked_tonight != 0: return False, "Delivery boat was ship wrecked."

        self.oil = min(100, self.oil + 40)
        return True, "Delivery boat brought 40 oil."

    # ------------------------------ Player Actions ------------------------------ #
    def bright_lamp(self):
        if self.oil < 8: return False, "You don't have enough oil."

        self.oil -= 8
        self._adjust_fatigue(12)

        self.ship_wreck_risk *= 0.25
        return True, "You brighten the lamp."

    def normal_watch(self):
        if self.oil < 5: return False, "You don't have enough oil."

        self.oil -= 5
        self._adjust_fatigue(8)
        return True, "You run a normal watch."

    def dim_lamp(self):
        if self.oil < 2: return False, "You don't have enough oil."

        self.ship_wreck_risk *= 2.5
        self.oil -= 2
        self._adjust_fatigue(-25)
        return True, "You dimmed the lamp and took a rest."

    def signal_ships(self):
        if self.oil < 4: return False, "You don't have enough oil."

        self.ship_wreck_risk *= 0.1
        self.oil -= 4
        self._adjust_fatigue(15)
        return True, "You signaled the ships."


    # ----------------------------- Display Functions ---------------------------- #
    def display_night_information(self):
        """ Display night information """
        print("\n" + "=" * 40)
        print("LIGHTHOUSE KEEPER SIMULATOR".center(40))
        print("=" * 40)
    
        print(f"\nNight: {self.night}/30")
        print("Weather:", self.weather.value.title())
        print("Ships Approaching:", self.ships_approaching)
    
        print("\n" + "-" * 40)
        print("Oil:", self.oil)
        print("Fatigue:", self.fatigue)
        print("Ships Saved:", self.ships_saved)
        print("Ships Wrecked:", self.ships_wrecked)
        print("-" * 40)
    
def main():
    game = LighthouseGame()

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

        game.advance_night()

        # Pause for player confirmation before continuing
        input("")

        if game.night == 31:
            final_score = game.ships_saved - (3 * game.ships_wrecked)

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