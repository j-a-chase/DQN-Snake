################################################################################
# Author: James A. Chase
# Date: 2026-12-09
# File: step_result.py
# Description: Represents the result from a singular step in the environment.
################################################################################

# imports
from .observation import Observation

from dataclasses import dataclass

@dataclass(frozen=True)
class StepResult:
    """
    The environment generates a result at the end of each step, providing useful
    information through an Observation, the calculated reward, and an indication
    of if the session has terminated or not.
    """
    observation: Observation
    reward: float
    terminated: bool

if __name__ == '__main__':
    assert False, "This file is not intended to be run directly."
