################################################################################
# Author: James A. Chase
# Date: 2026-11-21
# File: colors.py
# Description: An enum to manage the available colors for the game.
################################################################################

# imports
from enum import Enum

class Colors(Enum):
    TXT_COLOR = (0, 0, 0)
    BG_COLOR = (255, 255, 255)
    DARK_TXT_COLOR = (255, 255, 255)
    DARK_BG_COLOR = (0, 0, 0)
    SNAKE = (0, 255, 0)
    FOOD = (128, 128, 0)
    GRASS = (64, 128, 128)
    BTN   = (60, 60, 60)
    HOVER = (128, 128, 128)

if __name__ == '__main__':
    assert False, "This file is not intended to be run directly."
