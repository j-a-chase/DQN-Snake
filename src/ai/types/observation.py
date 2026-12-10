################################################################################
# Author: James A. Chase
# Date: 2026-12-08
# File: observation.py
# Description: Represents a singular observation within the environment.
################################################################################

# imports
from typing import NamedTuple, Literal

Binary = Literal[0, 1]

class Observation(NamedTuple):
    """
    Observation simply contains values of 0 or 1 to indicate boolean values.
    These were intentionally made binary values over booleans for future
    development integration with NumPy.
    """
    danger_ahead: Binary # forward would cause collision
    danger_left: Binary # left would cause collision
    danger_right: Binary # right would cause collision
    food_ahead: Binary # food is somewhere ahead of Snake
    food_behind: Binary # food is somewhere behind the Snake
    food_left: Binary # food is somewhere left of Snake
    food_right: Binary # food is somewhere right of Snake

if __name__ == '__main__':
    assert False, "This file is not intended to be run directly."
