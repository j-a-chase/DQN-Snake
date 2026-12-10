################################################################################
# Author: James A. Chase
# Date: 2026-12-08
# File: environment.py
# Description: The AI training environment
################################################################################

# imports
from ..core.enums import GameStatus
from ..core.objects import Snake, Food, Game, Coordinate, Direction

from .types import Observation, StepResult, Binary
from .enums import Action

from typing import Callable

ResetFactory = Callable[[], tuple[Snake, Food]]
Vector = tuple[int, int]

class Environment:
    def __init__(self, game: Game, factory: ResetFactory) -> None:
        """
        Initializer for Environment

        :param game: The Game instance to use for the simulation.
        :type game: Game
        :param factory: The factory used to provide new Snake and Food
                              objects for game resets.
        :type factory: ResetFactory
        """
        if not (isinstance(game, Game) and callable(factory)):
            raise TypeError("Invalid argument types for Environment")

        self._game = game
        self._factory = factory
        self._has_reset = False

    def reset(self) -> Observation:
        """
        Resets the Environment for another episode.
        """
        self._game.reset(*self._factory())
        self._game.start()
        self._has_reset = True
        return self._get_observation()

    def step(self, action: Action) -> StepResult:
        # validate input and state
        if not self._has_reset:
            raise RuntimeError("Environment has not been reset!")
        if self._game.status != GameStatus.RUNNING:
            raise RuntimeError("Game is not running!")
        if not isinstance(action, Action):
            raise TypeError("Invalid argument type for Action")

        # get the new direction and apply
        new_direction = self._get_new_direction(
            self._game.snake.direction,
            action
        )
        self._game.snake.direction = new_direction

        # advance game
        previous_score = self._game.score
        self._game.step()

        # determine termination status
        terminated = self._game.status in (GameStatus.GAME_OVER, GameStatus.WON)

        # calculate various result paths
        obs = self._get_observation()
        if self._game.status == GameStatus.GAME_OVER:
            return StepResult(obs, -1.0, terminated)
        
        if self._game.score > previous_score:
            return StepResult(obs, 1.0, terminated)

        return StepResult(obs, 0.0, terminated)

    def _get_danger_features(
            self,
            head: Coordinate,
            vfront: Vector,
            vleft: Vector,
            vright: Vector
        ) -> tuple[Binary, Binary, Binary]:
        """
        Calculates nearby danger based on Game's collision detection and move
        validation.

        :param head: The head of the Snake
        :type head: Coordinate
        :param vfront: The vector for the Snake moving forward
        :type vfront: Vector
        :param vleft: The vector for the Snake moving left
        :type vleft: Vector
        :param vright: The vector for the Snake moving right
        :type vright: Vector
        """
        return (
            0 if self._game.is_valid_move(head.translate(*vfront)) else 1,
            0 if self._game.is_valid_move(head.translate(*vleft)) else 1,
            0 if self._game.is_valid_move(head.translate(*vright)) else 1
        )

    def _get_food_features(
            self,
            displacement: Vector,
            vfront: Vector,
            vleft: Vector,
            vright: Vector
        ) -> tuple[Binary, Binary, Binary, Binary]:
        """
        Calculates which direction the Food is in relative to the Snake.
        """
        front_value = displacement[0]*vfront[0] + displacement[1]*vfront[1]
        left_value = displacement[0]*vleft[0] + displacement[1]*vleft[1]
        right_value = displacement[0]*vright[0] + displacement[1]*vright[1]
        return (
            1 if front_value > 0 else 0,
            1 if front_value < 0 else 0,
            1 if left_value > 0 else 0,
            1 if right_value > 0 else 0
        )

    def _get_observation(self) -> Observation:
        """
        Builds an observation of the environment based on the current game
        state.
        """
        # evaluate danger
        h = self._game.snake.head
        v_ahead = self._game.snake.direction.value
        v_left = (v_ahead[1], -v_ahead[0])
        v_right = (-v_ahead[1], v_ahead[0])
        danger_values = self._get_danger_features(h, v_ahead, v_left, v_right)

        # evaluate food position
        f = self._game.food.position
        food_values = self._get_food_features(
            (f.x - h.x, f.y - h.y), v_ahead, v_left, v_right
        )

        obs = Observation(*danger_values, *food_values)

        # food can be directly in line with snake, so combined values *could* be 0
        assert obs.food_ahead + obs.food_behind <= 1, f"Invalid observation state! {obs=}"
        assert obs.food_left + obs.food_right <= 1, f"Invalid observation state! {obs=}"

        return obs

    def _get_new_direction(
            self,
            direction: Direction,
            action: Action
        ) -> Direction:
        """
        Calculates the new Direction based on the relative Action from the
        Snake's current direction.

        :param direction: The Snake's current direction
        :type direction: Direction
        :param action: The Action to be taken
        :type action: Action
        :return: The new Direction for the Snake
        :rtype: Direction
        """
        if not isinstance(direction, Direction):
            raise TypeError("Invalid argument type for direction")
        if not isinstance(action, Action):
            raise TypeError("Invalid argument type for action")

        x, y = direction.value

        match (action):
            case Action.STRAIGHT:
                return direction
            case Action.TURN_LEFT:
                return Direction((y, -x))
            case Action.TURN_RIGHT:
                return Direction((-y, x))
            case _:
                raise ValueError("Invalid Action member")

if __name__ == '__main__':
    assert False, "This file is not intended to be run directly."
