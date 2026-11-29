################################################################################
# Author: James A. Chase
# Date: 2026-10-28
# File: coordinate.py
# Description: Represents a coordinate in the AI Snake game.
################################################################################

# imports
from dataclasses import dataclass

@dataclass(frozen=True)
class Coordinate:
    """
    Represents a coordinate in the AI Snake game.
    """
    x: int
    y: int

    def __post_init__(self) -> None:
        if (
            not (isinstance(self.x, int) and isinstance(self.y, int))
            or isinstance(self.x, bool)
            or isinstance(self.y, bool)
        ):
            raise TypeError("Invalid Argument types for Coordinate")

    def translate(self: Coordinate, dx: int = 0, dy: int = 0) -> Coordinate:
        """
        Returns a new Coordinate instance with the specified translation
        applied.

        :param dx: The horizontal translation to apply.
        :type dx: int
        :param dy: The vertical translation to apply.
        :type dy: int
        :return: A new Coordinate instance with the translation applied.
        :rtype: Coordinate
        """
        if isinstance(dx, bool) or isinstance(dy, bool):
            raise TypeError("Invalid Argument types for Coordinate.translate")
        
        return Coordinate(self.x + dx, self.y + dy)

if __name__ == '__main__':
    assert False, "This file is not intended to be run directly."
