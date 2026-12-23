import unittest
from unittest.mock import patch
from lighthouse import LighthouseGame, LightDirection
from config import *

class TestCoastlineSectors(unittest.TestCase):
    def setUp(self):
        with patch("lighthouse.random.choices", return_value=[__import__("lighthouse").Weather.CLEAR]):
            self.game = LighthouseGame()

        self.game.weather = __import__("lighthouse").Weather.CLEAR
        self.game.ship_wreck_risk = CLEAR_WRECK_RISK
        self.game.north_ships = 1
        self.game.south_ships = 1

    def test_north_illumination(self):
        self.game.light_direction = LightDirection.NORTH

        with patch("lighthouse.random.random", side_effect=[0.03, 0.03]):
            with patch.object(self.game.stats,"ship_saved") as saved:
                with patch.object(self.game.stats, "ship_wrecked") as wrecked:
                    self.game.run_night()

        saved.assert_called_once()
        wrecked.assert_called_once()

    def test_south_illumination(self):
        self.game.light_direction = LightDirection.SOUTH

        with patch("lighthouse.random.random", side_effect=[0.03, 0.03]):
            with patch.object(self.game.stats,"ship_saved") as saved:
                with patch.object(self.game.stats, "ship_wrecked") as wrecked:
                    self.game.run_night()

        saved.assert_called_once()
        wrecked.assert_called_once()

    def test_signal_ships_protects_both_sectors(self):
        self.game.light_direction = LightDirection.NORTH
        self.game.ships_signaled = True
        self.game.ship_wreck_risk = CLEAR_WRECK_RISK * SIGNAL_SHIPS_RISK_MULTIPLIER

        with patch("lighthouse.random.random", side_effect=[0.01, 0.01]):
            with patch.object(self.game.stats, "ship_saved") as saved:
                with patch.object(self.game.stats, "ship_wrecked") as wrecked:
                    self.game.run_night()

        self.assertEqual(saved.call_count, 2)
        wrecked.assert_not_called()

    def test_signal_ships_resets_after_advancing_night(self):
        self.game.ships_signaled = True

        with patch("lighthouse.random.choices", return_value=[self.game.weather]):
            with patch("lighthouse.random.random", return_value=0.5):
                self.game.advance_night("Test night")

        self.assertFalse(self.game.ships_signaled)

    def test_ship_distribution(self):
        with patch("lighthouse.random.randint", return_value=4):
            with patch("lighthouse.random.random", side_effect=[0.2, 0.7, 0.3, 0.8]):
                self.game.north_ships = 0
                self.game.south_ships = 0

                ships = self.game.generate_number_of_ships()

        self.assertEqual(ships, 4)
        self.assertEqual(self.game.north_ships + self.game.south_ships, 4)
        self.assertEqual(self.game.north_ships, 2)
        self.assertEqual(self.game.south_ships, 2)

if __name__ == "__main__":
    unittest.main()