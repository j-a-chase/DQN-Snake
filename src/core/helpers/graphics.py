################################################################################
# Author: James A. Chase
# Date: 2026-10-28
# File: graphics.py
# Description: Graphics helper functions using Pygame.
################################################################################

# imports
from .colors import Colors

import pygame

def draw_rect(surface: pygame.Surface, color: Colors, x: int, y: int, width: int, height: int) -> None:
    """
    Draws a rectangle on the given Pygame surface.

    :param surface: The Pygame surface on which to draw the rectangle.
    :type surface: pygame.Surface
    :param color: The color of the rectangle.
    :type color: Color
    :param x: The x-coordinate of the top-left corner of the rectangle.
    :type x: int
    :param y: The y-coordinate of the top-left corner of the rectangle.
    :type y: int
    :param width: The width of the rectangle.
    :type width: int
    :param height: The height of the rectangle.
    :type height: int
    """
    pygame.draw.rect(surface, color.value, (x, y, width, height))

def draw_square(surface: pygame.Surface, color: Colors, x: int, y: int, size: int) -> None:
    """
    Draws a square on the given Pygame surface.

    :param surface: The Pygame surface on which to draw the square.
    :type surface: pygame.Surface
    :param color: The color of the square.
    :type color: Color
    :param x: The x-coordinate of the top-left corner of the square.
    :type x: int
    :param y: The y-coordinate of the top-left corner of the square.
    :type y: int
    :param size: The size of the square.
    :type size: int
    """
    draw_rect(surface, color, x, y, size, size)

if __name__ == '__main__':
    assert False, "This file is not intended to be run directly."
