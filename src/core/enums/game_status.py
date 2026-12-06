################################################################################
# Author: James A. Chase
# Date: 2026-11-28
# File: game_status.py
# Description: A simple enum for tracking the game state.
################################################################################

# imports
from enum import Enum, auto

class GameStatus(Enum):
    READY = auto()
    RUNNING = auto()
    GAME_OVER = auto()
    WON = auto()

if __name__ == '__main__':
    assert False, "This file is not intended to be run directly."
