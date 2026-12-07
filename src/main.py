################################################################################
# Author: James A. Chase
# Date: 2026-10-27
# File: main.py
# Description: Main program entry point for the AI Snake game
################################################################################

# imports
from core.engine import Engine
from core.objects import Game, Snake, Food, Coordinate, Direction

import random

def main() -> None:
    """
    Main Program Entry Point
    """
    e = Engine(Game(
        20,
        20,
        Snake(Coordinate(5, 5), Direction.RIGHT),
        Food(Coordinate(8, 8), random.Random())
    ))
    e.run()

if __name__ == '__main__':
    main()
