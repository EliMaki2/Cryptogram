import random
import runpy
import unittest
from unittest.mock import patch

import pygame

from Cryptogram import Moonpanel


class TestMoonpanelPath(unittest.TestCase):
    def setUp(self):
        self.panel = Moonpanel.__new__(Moonpanel)
        self.panel.grid_x = self.panel.grid_y = 5
        self.panel.start = (0, 0)
        self.panel.end = (4, 4)
        self.panel.grid = [[" "] * 5 for _ in range(5)]
        self.panel.visited = []

    def test_seed_that_previously_froze_reaches_end(self):
        state = random.getstate()
        self.addCleanup(random.setstate, state)
        random.seed(0)
        path = self.panel.generate_path()
        self.assertEqual(path[0], self.panel.start)
        self.assertEqual(path[-1], self.panel.end)
        self.assertEqual(len(path), len(set(path)))
        for (x1, y1), (x2, y2) in zip(path, path[1:]):
            self.assertEqual(abs(x1 - x2) + abs(y1 - y2), 1)

    def test_backtracks_from_dead_end(self):
        self.panel.grid_x = self.panel.grid_y = 3
        self.panel.end = (2, 2)
        self.panel.grid = [[" "] * 3 for _ in range(3)]
        self.panel.grid[2][0] = self.panel.grid[1][1] = "x"
        choices = []

        def choose_first(moves, weights, k):
            choices.append(moves[0])
            return [moves[0]]

        with patch("Cryptogram.random.choices", side_effect=choose_first):
            path = self.panel.generate_path()
        self.assertEqual(choices[0], (1, 0))
        self.assertEqual(path, [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)])

    def test_unreachable_end_raises(self):
        self.panel.grid[1][0] = self.panel.grid[0][1] = "x"
        with self.assertRaisesRegex(ValueError, "No path exists"):
            self.panel.generate_path()

    def test_available_moves_excludes_consecutive_blocked_cells(self):
        self.panel.grid[2][1] = "x"
        self.panel.grid[1][2] = "x"
        self.panel.visited = [(0, 1)]
        self.assertEqual(self.panel.check_available_moves(1, 1, [(1, 0)]), [])

    def test_cell_ahead_extends_previous_move(self):
        self.assertEqual(
            self.panel.get_cell_ahead([(0, 0), (1, 0)], (1, 0)),
            (2, 0),
        )
        self.assertIsNone(self.panel.get_cell_ahead([(3, 0), (4, 0)], (4, 0)))


class TestGameDisplay(unittest.TestCase):
    def test_game_presents_drawn_frame(self):
        quit_event = pygame.event.Event(pygame.QUIT)
        with patch("Pyscreen.windows", []), \
             patch("pygame.event.get", return_value=[quit_event]), \
             patch("pygame.display.flip") as flip, \
             patch("pygame.quit"):
            runpy.run_module("Cryptogram", run_name="__main__")
        flip.assert_called_once()


if __name__ == "__main__":
    unittest.main()
