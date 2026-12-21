import unittest
from unittest.mock import patch

from lighthouse import LighthouseGame, Weather, Event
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
        obj.sailors_saved = 0
        obj.sailors_saved_tonight = 2

        obj._clear_night_stats()

        self.assertEqual(obj.ships_saved, 13)
        self.assertEqual(obj.ships_wrecked, 3)
        self.assertEqual(obj.sailors_saved, 2)
        self.assertEqual(obj.ships_saved_tonight, 0)
        self.assertEqual(obj.ships_wrecked_tonight, 0)
        self.assertEqual(obj.sailors_saved_tonight, 0)

    def test_event_generation_event(self):
        obj = LighthouseGame()

        with patch("lighthouse.random.random", return_value=0.2):
            event = obj.generate_event()

        self.assertIsInstance(event, Event)

    def test_event_generation_no_event(self):
        obj = LighthouseGame()

        with patch("lighthouse.random.random", return_value=0.5):
            event = obj.generate_event()

        self.assertIsNone(event)

    def test_fog_bank_event(self):
        obj = LighthouseGame()
        obj.event = Event.FOG_BANK
        obj.ship_wreck_risk = 0.02

        obj.apply_event()

        self.assertAlmostEqual(obj.ship_wreck_risk, 0.02 * FOG_BANK_RISK_MULTIPLIER)

    def test_calm_seas(self):
        obj = LighthouseGame()
        obj.event = Event.CALM_SEAS
        obj.ship_wreck_risk = 0.02

        obj.apply_event()

        self.assertAlmostEqual(obj.ship_wreck_risk, 0.02 * CALM_SEAS_RISK_MULTIPLIER)

    def test_supply_cache_event(self):
        obj = LighthouseGame()
        obj.event = Event.SUPPLY_CACHE
        obj.oil = 50

        obj.apply_event()

        self.assertEqual(obj.oil, 50 + SUPPLY_CACHE_OIL_BONUS)

    def test_supply_cache_oil_cap(self):
        obj = LighthouseGame()
        obj.event = Event.SUPPLY_CACHE
        obj.oil = 95

        obj.apply_event()

        self.assertEqual(obj.oil, 100)

    def test_lamp_trouble_oil_fix(self):
        obj = LighthouseGame()
        obj.event = Event.LAMP_TROUBLE
        obj.oil = 15

        obj.apply_event()

        self.assertEqual(obj.oil, 5)

    def test_lamp_trouble_insufficient_oil(self):
        obj = LighthouseGame()
        obj.event = Event.LAMP_TROUBLE
        obj.ship_wreck_risk = 0.02
        obj.oil = 8

        obj.apply_event()

        self.assertEqual(obj.ship_wreck_risk, 0.02 * LAMP_TROUBLE_RISK_MULTIPLIER)
        self.assertEqual(obj.oil, 8)

    def test_stranded_sailor_event(self):
        obj = LighthouseGame()
        obj.event = Event.STRANDED_SAILOR
        obj.sailors_saved_tonight = 0
        obj.fatigue = 30

        obj.apply_event()

        self.assertEqual(obj.sailors_saved_tonight, 1)
        self.assertEqual(obj.fatigue, 30 + STRANDED_SAILOR_FATIGUE_COST)

    def test_quiet_night_event(self):
        obj = LighthouseGame()
        obj.event = Event.QUIET_NIGHT
        obj.fatigue = 40

        obj.apply_event()

        self.assertEqual(obj.fatigue, 40 - QUIET_NIGHT_FATIGUE_RECOVERY)


if __name__ == "__main__":
    unittest.main()