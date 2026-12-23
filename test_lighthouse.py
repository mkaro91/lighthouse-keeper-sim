import unittest
from unittest.mock import patch

import random

from lighthouse import LighthouseGame, Weather
from config import *
from event import Event, EventType

class TestLighthouseGame(unittest.TestCase):
    # Fatigue should never drop below zero
    def test_fatigue_lower_limit(self):
        obj = LighthouseGame()
        obj.resources.fatigue = 10
        obj.resources.adjust_fatigue(-25)

        self.assertEqual(obj.resources.fatigue, 0)

    # Fatigue should never go above 100
    def test_fatigue_upper_limit(self):
        obj = LighthouseGame()
        obj.resources.fatigue = 98
        obj.resources.adjust_fatigue(10)

        self.assertEqual(obj.resources.fatigue, 100)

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
        obj.resources.fatigue = 80

        self.assertAlmostEqual(obj.calculate_wreck_risk(), CLEAR_WRECK_RISK * HIGH_FATIGUE_RISK_MULTIPLIER)

    # Cloudy weather with high fatigue should have a ship wreck risk of 0.08 * 1.5
    def test_ship_wreck_risk_in_cloudy_weather_high_fatigue(self):
        obj = LighthouseGame()
        obj.weather = Weather.CLOUDY
        obj.resources.fatigue = 80

        self.assertAlmostEqual(obj.calculate_wreck_risk(), CLOUDY_WRECK_RISK * HIGH_FATIGUE_RISK_MULTIPLIER)

    # Stormy weather with high fatigue should have a ship wreck risk of 0.18 * 1.5
    def test_ship_wreck_risk_in_stormy_weather_high_fatigue(self):
        obj = LighthouseGame()
        obj.weather = Weather.STORMY
        obj.resources.fatigue = 80

        self.assertAlmostEqual(obj.calculate_wreck_risk(), STORMY_WRECK_RISK * HIGH_FATIGUE_RISK_MULTIPLIER)

    # Clearing night stats should add night stats to total stats and preserve total stats while clearing night stats
    def test_clearing_night_stats(self):
        obj = LighthouseGame()
        obj.stats.ships_saved = 10
        obj.stats.ships_saved_tonight = 3
        obj.stats.ships_wrecked = 2
        obj.stats.ships_wrecked_tonight = 1
        obj.stats.sailors_saved = 0
        obj.stats.sailors_saved_tonight = 2

        obj.stats.clear_night_stats()

        self.assertEqual(obj.stats.ships_saved, 13)
        self.assertEqual(obj.stats.ships_wrecked, 3)
        self.assertEqual(obj.stats.sailors_saved, 2)
        self.assertEqual(obj.stats.ships_saved_tonight, 0)
        self.assertEqual(obj.stats.ships_wrecked_tonight, 0)
        self.assertEqual(obj.stats.sailors_saved_tonight, 0)

    def test_event_generation_event(self):
        obj = LighthouseGame()

        with patch("event.random.random", return_value=0.2):
            obj.event_manager.generate_event(random.choice(list(EventType)))

        self.assertIsInstance(obj.event_manager.event, Event)

    def test_event_generation_no_event(self):
        obj = LighthouseGame()

        with patch("event.random.random", return_value=0.5):
            obj.event_manager.generate_event(random.choice(list(EventType)))

        self.assertIsNone(obj.event_manager.event)

    def test_fog_bank_event(self):
        obj = LighthouseGame()
        obj.event_manager.event = Event.FOG_BANK
        obj.ship_wreck_risk = 0.02

        obj.apply_event()

        self.assertAlmostEqual(obj.ship_wreck_risk, 0.02 * FOG_BANK_RISK_MULTIPLIER)

    def test_calm_seas(self):
        obj = LighthouseGame()
        obj.event_manager.event = Event.CALM_SEAS
        obj.ship_wreck_risk = 0.02

        obj.apply_event()

        self.assertAlmostEqual(obj.ship_wreck_risk, 0.02 * CALM_SEAS_RISK_MULTIPLIER)

    def test_supply_cache_event(self):
        obj = LighthouseGame()
        obj.event_manager.event = Event.SUPPLY_CACHE
        obj.resources.oil = 50

        obj.apply_event()

        self.assertEqual(obj.resources.oil, 50 + SUPPLY_CACHE_OIL_BONUS)

    def test_supply_cache_oil_cap(self):
        obj = LighthouseGame()
        obj.event_manager.event = Event.SUPPLY_CACHE
        obj.resources.oil = 95

        obj.apply_event()

        self.assertEqual(obj.resources.oil, 100)

    def test_lamp_trouble_oil_fix(self):
        obj = LighthouseGame()
        obj.event_manager.event = Event.LAMP_TROUBLE
        obj.resources.oil = 15

        obj.apply_event()

        self.assertEqual(obj.resources.oil, 5)

    def test_lamp_trouble_insufficient_oil(self):
        obj = LighthouseGame()
        obj.event_manager.event = Event.LAMP_TROUBLE
        obj.ship_wreck_risk = 0.02
        obj.resources.oil = 8

        obj.apply_event()

        self.assertEqual(obj.ship_wreck_risk, 0.02 * LAMP_TROUBLE_RISK_MULTIPLIER)
        self.assertEqual(obj.resources.oil, 8)

    def test_stranded_sailor_event(self):
        obj = LighthouseGame()
        obj.event_manager.event = Event.STRANDED_SAILOR
        obj.sailors_saved_tonight = 0
        obj.resources.fatigue = 30

        obj.apply_event()

        self.assertEqual(obj.stats.sailors_saved_tonight, 1)
        self.assertEqual(obj.resources.fatigue, 30 + STRANDED_SAILOR_FATIGUE_COST)

    def test_quiet_night_event(self):
        obj = LighthouseGame()
        obj.event_manager.event = Event.QUIET_NIGHT
        obj.resources.fatigue = 40

        obj.apply_event()

        self.assertEqual(obj.resources.fatigue, 40 - QUIET_NIGHT_FATIGUE_RECOVERY)


if __name__ == "__main__":
    unittest.main()