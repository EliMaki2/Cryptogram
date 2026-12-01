import unittest

import pygame

from Pyscreen import Sprite, create_sprite


class TestSpriteScaling(unittest.TestCase):
    def setUp(self):
        image = pygame.Surface((10, 6), pygame.SRCALPHA)
        image.fill((255, 255, 255, 255))
        self.sprite = Sprite(image, 30, 30, hitboxes=[pygame.Rect(2, 1, 4, 2)])

    def draw_bounds(self):
        surface = pygame.Surface((80, 80), pygame.SRCALPHA)
        self.sprite.draw_loop(surface)
        return surface.get_bounding_rect()

    def test_scales_axes_independently_and_updates_hitbox(self):
        self.sprite.scale(2, 1)
        self.assertEqual(self.draw_bounds(), pygame.Rect(20, 27, 20, 6))
        self.assertEqual(self.sprite.hitboxes, [pygame.Rect(24, 28, 8, 2)])
        self.sprite.scale(factor_y=2)
        self.assertEqual(self.draw_bounds(), pygame.Rect(20, 24, 20, 12))
        self.assertEqual(self.sprite.hitboxes, [pygame.Rect(24, 26, 8, 4)])

    def test_scales_in_sprite_axes_before_rotation(self):
        self.sprite.rotate(90)
        self.sprite.scale(2, 1)
        self.assertEqual(self.sprite.hitboxes, [pygame.Rect(28, 28, 2, 8)])
        bounds = self.draw_bounds()
        self.assertGreater(bounds.height, bounds.width)
        self.assertTrue(self.sprite.collide_point((29, 30)))
        self.assertFalse(self.sprite.collide_point((25, 30)))

    def test_uniform_scale_and_factory_axis_options(self):
        self.sprite.scale(2)
        self.assertEqual(self.draw_bounds(), pygame.Rect(20, 24, 20, 12))
        sprite = create_sprite("moonpanel_path_empty", 0, 0, scale=2, scale_y=1)
        self.assertEqual(sprite._scaled_size(), (200, 25))

    def test_invalid_factors_raise_without_changing_scale(self):
        with self.assertRaises(ValueError):
            self.sprite.scale(0, 2)
        self.assertEqual((self.sprite.scale_x, self.sprite.scale_y), (1, 1))


if __name__ == "__main__":
    unittest.main()
