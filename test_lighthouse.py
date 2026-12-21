import unittest
from lighthouse import LighthouseGame, Weather
from config import *

class TestLighthouseGame(unittest.TestCase):
    # Fatigue should never drop below zero
    def test_fatigue_lower_limit(self):
        obj = LighthouseGame()
        obj.fatigue = 10
        obj._adjust_fatigue(-25)

        self.assertEqual(obj.fatigue, 0)

    # Fatigue should never go above 100
    def test_fatigue_upper_limit(self):
        obj = LighthouseGame()
        obj.fatigue = 98
        obj._adjust_fatigue(10)

        self.assertEqual(obj.fatigue, 100)

    # Clear weather should have a ship wreck risk of 0.02
    def test_ship_wreck_risk_in_clear_weather(self):
        obj = LighthouseGame()
        obj.weather = Weather.CLEAR

        self.assertEqual(obj.calculate_wreck_risk(), CLEAR_WRECK_RISK)

    # Cloudy weather should have a ship wreck risk of 0.08
    def test_ship_wreck_risk_in_cloudy_weather(self):
        obj = LighthouseGame()
        obj.weather = Weather.CLOUDY

        self.assertEqual(obj.calculate_wreck_risk(), CLOUDY_WRECK_RISK)

    # Stormy weather should have a ship wreck risk of 0.25
    def test_ship_wreck_risk_in_stormy_weather(self):
        obj = LighthouseGame()
        obj.weather = Weather.STORMY

        self.assertEqual(obj.calculate_wreck_risk(), STORMY_WRECK_RISK)

    # Clear weather with high fatigue should have a ship wreck risk of 0.02 * 1.5
    def test_ship_wreck_risk_in_clear_weather_high_fatigue(self):
        obj = LighthouseGame()
        obj.weather = Weather.CLEAR
        obj.fatigue = 80

        self.assertAlmostEqual(obj.calculate_wreck_risk(), CLEAR_WRECK_RISK * HIGH_FATIGUE_RISK_MULTIPLIER)

    # Cloudy weather with high fatigue should have a ship wreck risk of 0.08 * 1.5
    def test_ship_wreck_risk_in_cloudy_weather_high_fatigue(self):
        obj = LighthouseGame()
        obj.weather = Weather.CLOUDY
        obj.fatigue = 80

        self.assertAlmostEqual(obj.calculate_wreck_risk(), CLOUDY_WRECK_RISK * HIGH_FATIGUE_RISK_MULTIPLIER)

    # Stormy weather with high fatigue should have a ship wreck risk of 0.18 * 1.5
    def test_ship_wreck_risk_in_stormy_weather_high_fatigue(self):
        obj = LighthouseGame()
        obj.weather = Weather.STORMY
        obj.fatigue = 80

        self.assertAlmostEqual(obj.calculate_wreck_risk(), STORMY_WRECK_RISK * HIGH_FATIGUE_RISK_MULTIPLIER)

    # Clearing night stats should add night stats to total stats and preserve total stats while clearing night stats
    def test_clearing_night_stats(self):
        obj = LighthouseGame()
        obj.ships_saved = 10
        obj.ships_saved_tonight = 3
        obj.ships_wrecked = 2
        obj.ships_wrecked_tonight = 1

        obj._clear_night_stats()

        self.assertEqual(obj.ships_saved, 13)
        self.assertEqual(obj.ships_wrecked, 3)
        self.assertEqual(obj.ships_saved_tonight, 0)
        self.assertEqual(obj.ships_wrecked_tonight, 0)

if __name__ == "__main__":
    unittest.main()