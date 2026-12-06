################################################################################
# Author: James A. Chase
# Date: 2026-11-28
# File: game.py
# Description: Manages game interactions like collision detection, movement,
#              scoring, etc.
################################################################################

# imports
from ..enums import GameStatus

from .snake import Snake
from .food import Food
from .coordinate import Coordinate

class Game:
    def __init__(
        self,
        width: int,
        height: int,
        snake: Snake,
        food: Food
    ) -> None:
        """
        Initializer for Game

        :param width: The 'board' width
        :type width: int
        :param height: The 'board' height
        :type height: int
        :param snake: The Snake game object
        :type snake: Snake
        :param food: The Food game object
        :type food: Food
        """
        if isinstance(width, bool) or isinstance(height, bool):
            raise TypeError("Invalid argument types for Game")
        if not (
            isinstance(width, int) and
            isinstance(height, int) and
            isinstance(snake, Snake) and
            isinstance(food, Food)
        ):
            raise TypeError("Invalid argument types for Game")
        if width < 1 or height < 1:
            raise ValueError("Invalid board dimensions provided for Game")
        
        self._width = width
        self._height = height

        self.reset(snake, food)

    @property
    def status(self) -> GameStatus:
        """
        Get the current game status

        :return: The current game status
        :rtype: GameStatus
        """
        return self._status

    @property
    def score(self) -> int:
        """
        Get the current score

        :return: The current score
        :rtype: int
        """
        return self._score

    @property
    def width(self) -> int:
        """
        Get the 1-based game width.

        :return: The current game width
        :rtype: int
        """
        return self._width

    @property
    def height(self) -> int:
        """
        Get the 1-based game height.

        :return: The current game height
        :rtype: int
        """
        return self._height

    @property
    def snake(self) -> Snake:
        """
        Get the Snake object

        :return: The Snake object.
        :rtype: Snake
        """
        return self._snake

    @property
    def food(self) -> Food:
        """
        Get the Food object

        :return: The Food object.
        :rtype: Food
        """
        return self._food

    def start(self) -> None:
        """
        Starts the game!
        """
        if self._status != GameStatus.READY:
            return

        self._status = GameStatus.RUNNING

    def step(self) -> None:
        """
        Moves the game forward by one step, handling movement, collision, and
        state updates.
        """
        if self._status != GameStatus.RUNNING:
            return

        dx, dy = self._snake.direction.value
        next_move = self._snake.head.translate(dx, dy)
        if not self._is_valid_move(next_move):
            self._status = GameStatus.GAME_OVER
            return
        
        if next_move == self._food.position:
            available_positions = set()
            for x in range(1, self._width + 1):
                for y in range(1, self._height + 1):
                    available_positions.add(Coordinate(x, y))
            available_positions = sorted(available_positions.difference(
                [next_move, *self._snake.body]
            ), key=lambda c: (c.x, c.y))
            self._snake.grow()
            if not self._food.relocate(available_positions):
                self._status = GameStatus.WON
            self._score += 1
        self._snake.move()

    def reset(self, snake: Snake, food: Food) -> None:
        """
        Resets the game to its initial state.

        :param snake: The new Snake object
        :type snake: Snake
        :param food: The new Food object
        :type food: Food
        """
        if not (isinstance(snake, Snake) and isinstance(food, Food)):
            raise TypeError("Invalid argument types for Game.reset")

        for seg in snake.body:
            if (
                seg.x < 1 or 
                seg.x > self._width or
                seg.y < 1 or
                seg.y > self._height
            ):
                raise ValueError("Invalid Snake position")

        if len(snake.body) != len(set(snake.body)):
            raise ValueError("Invalid Snake body")

        fp = food.position
        if (
            fp.x < 1 or 
            fp.x > self._width or
            fp.y < 1 or
            fp.y > self._height
        ):
            raise ValueError("Invalid Food position")
        
        if food.position in snake.body:
            raise ValueError("Food cannot start inside Snake")

        self._snake = snake
        self._food = food
        self._score = 0
        self._status = GameStatus.READY

    def _is_valid_move(self, move: Coordinate) -> bool:
        """
        Determines if a provided move is valid within game rule constraints.

        :param move: A Coordinate object indicating where the move is going.
        :type move: Coordinate
        :return: True if valid, False otherwise
        :rtype: bool
        """
        if (
            move.x < 1 or
            move.x > self._width or
            move.y < 1 or
            move.y > self._height
        ):
            return False
        if self._snake.will_grow_on_next_move and move in self.snake.body:
            return False
        if move in self.snake.body[:-1]:
            return False
        return True

if __name__ == '__main__':
    assert False, "This file is not intended to be run directly."
