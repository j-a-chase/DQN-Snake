################################################################################
# Author: James A. Chase
# Date: 2026-12-08
# File: action.py
# Description: An enum representing the actions available in the AI environment.
################################################################################

# imports
from enum import Enum

class Action(Enum):
    STRAIGHT = 0
    TURN_LEFT = 1
    TURN_RIGHT = 2

if __name__ == '__main__':
    assert False, "This file is not intended to be run directly."
