################################################################################
# Author: James A. Chase
# Date: 2026-10-28
# File: snake.py
# Description: Represents the snake object in the AI Snake game.
################################################################################

# imports
from .coordinate import Coordinate
from .direction import Direction

class Snake:
    """
    Represents the snake object in the AI Snake game.
    """
    def __init__(
            self,
            start_pos: Coordinate,
            direction: Direction
        ) -> None:
        """
        Initializer for the Snake class.
        """
        if not (
            isinstance(start_pos, Coordinate) and
            isinstance(direction, Direction)
        ):
            raise TypeError("Invalid Arguments")

        self._body: list[Coordinate] = [start_pos]
        self._direction = direction
        self._growth_pending = 0

    def move(self) -> None:
        """
        Moves the snake in the current direction, consuming available growth if
        available.
        """
        dx, dy = self._direction.value
        new_head = self.head.translate(dx ,dy)
        tail = self._body.pop()
        self._body = [new_head] + self._body
        if self._growth_pending:
            self._body.append(tail)
            self._growth_pending -= 1

    def grow(self) -> None:
        """
        Increments the internal pending growth counter by 1
        """
        self._growth_pending += 1

    @property
    def body(self) -> tuple[Coordinate, ...]:
        """The Snake's body"""
        return tuple(self._body)

    @property
    def head(self) -> Coordinate:
        """The head of the Snake."""
        return self._body[0]

    @property
    def direction(self) -> Direction:
        """The direction the Snake is facing."""
        return self._direction

    @direction.setter
    def direction(self, direction: Direction) -> None:
        """
        Sets the direction of the snake.

        :param direction: The new direction for the snake.
        :type direction: Direction
        """
        match direction:
            case Direction.LEFT:
                if self._direction == Direction.RIGHT:
                    return
            case Direction.RIGHT:
                if self._direction == Direction.LEFT:
                    return
            case Direction.UP:
                if self._direction == Direction.DOWN:
                    return
            case Direction.DOWN:
                if self._direction == Direction.UP:
                    return
            case _:
                raise TypeError("Unknown Direction")
        
        self._direction = direction

    @property
    def will_grow_on_next_move(self) -> bool:
        return self._growth_pending > 0

if __name__ == '__main__':
    assert False, "This file is not intended to be run directly."
