################################################################################
# Author: James A. Chase
# Date: 2026-11-27
# File: direction.py
# Description: A simple enum for standard directional movement.
################################################################################

# imports
from enum import Enum

class Direction(Enum):
    LEFT  = (-1, 0)
    UP    = (0, -1)
    RIGHT = (1, 0)
    DOWN  = (0, 1)

if __name__ == '__main__':
    assert False, "This file is not intended to be run directly."
