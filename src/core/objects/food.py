################################################################################
# Author: James A. Chase
# Date: 2026-10-28
# File: food.py
# Description: Represents the food object in the game.
################################################################################

# imports
from .coordinate import Coordinate

from typing import Sequence
import random

class Food:
    """
    Represents the food object in the game.
    """
    def __init__(self, position: Coordinate, rng: random.Random) -> None:
        """
        Constructor

        :param position: The position for the Food
        :type position: Coordinate
        :param rng: The random number generator for the Food class
        :type rng: random.Random
        """
        if not (isinstance(position, Coordinate) and isinstance(rng, random.Random)):
            raise TypeError("Invalid Arguments")

        self._position = position
        self._rng = rng

    @property
    def position(self) -> Coordinate:
        return self._position

    def relocate(self, available_positions: Sequence[Coordinate]) -> bool:
        """
        Moves the food object to a random available position.

        :param available_positions: A sequence of available Coordinates
        :type available_positions: Sequence[Coordinate]
        :return: A boolean value indicating if the Food moved or not
        :rtype: bool
        """
        if not isinstance(available_positions, Sequence):
            raise TypeError("Invalid Argument type for available_positions")

        if not available_positions:
            return False
        
        if not all(isinstance(x, Coordinate) for x in available_positions):
            raise TypeError("Invalid Argument type for available_positions")
        
        self._position = self._rng.choice(available_positions)
        return True

if __name__ == '__main__':
    assert False, "This file is not intended to be run directly."
