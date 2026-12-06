################################################################################
# Author: James A. Chase
# Date: 2026-12-03
# File: test_game.py
# Description: 
################################################################################

# imports
import pytest
from coverage import Coverage
from pathlib import Path

cov = None
if __name__ == "__main__":
    import sys
    ROOT = Path(__file__).resolve().parents[2]
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    cov = Coverage(
        data_file=None,
        source=["src/core/objects"],
        branch=True
    )
    cov.exclude("if __name__ == .__main__.:")
    cov.start()

# test imports
from src.core.enums import GameStatus
from src.core.objects import Game, Snake, Food, Coordinate, Direction

import random

class FakeRandom(random.Random):
    def __init__(self, idx=1):
        self._idx = idx

    def choice(self, seq):
        return seq[self._idx]

class BasicSnake(Snake):
    def __init__(self):
        super().__init__(Coordinate(5, 5), Direction.RIGHT)

class BasicFood(Food):
    def __init__(self):
        super().__init__(Coordinate(8, 8), FakeRandom())

def test_init():
    # setup
    width = height = 20
    snake = BasicSnake()
    food = BasicFood()

    # execute
    game = Game(width, height, snake, food)

    # verify
    assert game._width == width
    assert game._height == height
    assert game._snake is snake
    assert game._food is food
    assert game._status == GameStatus.READY
    assert game._score == 0

def test_init_invalid():
    # setup / execute / verify
    with pytest.raises(TypeError):
        Game(
            "asdf", # pyright: ignore[reportArgumentType]
            20,
            BasicSnake(),
            BasicFood()
        )
    with pytest.raises(TypeError):
        Game(
            20,
            "asdf", # pyright: ignore[reportArgumentType]
            BasicSnake(),
            BasicFood()
        )
    with pytest.raises(TypeError):
        Game(
            20,
            20,
            BasicFood(), # pyright: ignore[reportArgumentType]
            BasicFood()
        )
    with pytest.raises(TypeError):
        Game(
            20,
            20,
            BasicSnake(),
            BasicSnake() # pyright: ignore[reportArgumentType]
        )
    with pytest.raises(TypeError):
        Game(
            True,
            20,
            BasicSnake(),
            BasicFood()
        )
    with pytest.raises(TypeError):
        Game(
            20,
            True,
            BasicSnake(),
            BasicFood()
        )
    with pytest.raises(ValueError):
        Game(
            0,
            20,
            BasicSnake(),
            BasicFood()
        )
    with pytest.raises(ValueError):
        Game(
            20,
            0,
            BasicSnake(),
            BasicFood()
        )
    with pytest.raises(ValueError):
        Game(
            -1,
            20,
            BasicSnake(),
            BasicFood()
        )
    with pytest.raises(ValueError):
        Game(
            20,
            -1,
            BasicSnake(),
            BasicFood()
        )

def test_status():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())

    # execute
    status = g.status

    # verify
    assert status == GameStatus.READY

def test_status_immutable():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())

    # execute / verify
    with pytest.raises(AttributeError):
        g.status = GameStatus.RUNNING # pyright: ignore[reportAttributeAccessIssue]

def test_score():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())

    # execute
    score = g.score

    # verify
    assert score == 0

def test_score_immutable():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())

    # execute / verify
    with pytest.raises(AttributeError):
        g.score = 50 # pyright: ignore[reportAttributeAccessIssue]

def test_width():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())

    # execute
    width = g.width

    # verify
    assert width == 20

def test_width_immutable():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())

    # execute / verify
    with pytest.raises(AttributeError):
        g.width = 40 # pyright: ignore[reportAttributeAccessIssue]

def test_height():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())

    # execute
    height = g.height

    # verify
    assert height == 20

def test_height_immutable():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())

    # execute / verify
    with pytest.raises(AttributeError):
        g.height = 40 # pyright: ignore[reportAttributeAccessIssue]

def test_snake():
    # setup
    g = Game(20, 20, s := BasicSnake(), BasicFood())

    # execute
    snake = g.snake

    # verify
    assert snake is s

def test_snake_immutable():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())

    # execute / verify
    with pytest.raises(AttributeError):
        g.snake = Snake(Coordinate(6, 6), Direction.LEFT) # pyright: ignore[reportAttributeAccessIssue]

def test_food():
    # setup
    g = Game(20, 20, BasicSnake(), f := BasicFood())

    # execute
    food = g.food

    # verify
    assert food is f

def test_food_immutable():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())

    # execute / verify
    with pytest.raises(AttributeError):
        g.food = Food(Coordinate(9, 9), FakeRandom()) # pyright: ignore[reportAttributeAccessIssue]

def test_start():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())
    assert g.status == GameStatus.READY

    # execute
    g.start()

    # verify
    assert g.status == GameStatus.RUNNING

def test_start_no_op():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())

    # execute / verify
    g._status = GameStatus.WON
    g.start()
    assert g.status == GameStatus.WON

    g._status = GameStatus.RUNNING
    g.start()
    assert g.status == GameStatus.RUNNING

    g._status = GameStatus.GAME_OVER
    g.start()
    assert g.status == GameStatus.GAME_OVER

def test_step():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())
    g.start()

    # execute
    g.step()

    # verify
    assert g.snake.direction == Direction.RIGHT
    assert g.snake.head == Coordinate(6, 5)
    assert g.food.position == Coordinate(8, 8)
    assert len(g.snake.body) == 1
    assert g.score == 0

def test_step_no_op():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())

    # execute / verify
    g.step()
    assert g.status == GameStatus.READY
    assert g.snake.direction == Direction.RIGHT
    assert g.snake.head == Coordinate(5, 5)
    assert g.food.position == Coordinate(8, 8)
    assert len(g.snake.body) == 1
    assert g.score == 0

    g._status = GameStatus.WON
    g.step()
    assert g.status == GameStatus.WON
    assert g.snake.direction == Direction.RIGHT
    assert g.snake.head == Coordinate(5, 5)
    assert g.food.position == Coordinate(8, 8)
    assert len(g.snake.body) == 1
    assert g.score == 0

    g._status = GameStatus.GAME_OVER
    g.step()
    assert g.status == GameStatus.GAME_OVER
    assert g.snake.direction == Direction.RIGHT
    assert g.snake.head == Coordinate(5, 5)
    assert g.food.position == Coordinate(8, 8)
    assert len(g.snake.body) == 1
    assert g.score == 0

def test_step_invalid_move():
    # setup
    g = Game(20, 20, Snake(Coordinate(20, 20), Direction.RIGHT), BasicFood())
    g.start()

    # execute
    g.step()

    # verify
    assert g.status == GameStatus.GAME_OVER
    assert g.snake.direction == Direction.RIGHT
    assert g.snake.head == Coordinate(20, 20)
    assert g.food.position == Coordinate(8, 8)
    assert len(g.snake.body) == 1
    assert g.score == 0

def test_step_with_food_collision():
    # setup
    g = Game(20, 20, Snake(Coordinate(7, 8), Direction.RIGHT), BasicFood())
    g.start()

    # execute
    g.step()

    # verify
    assert g.status == GameStatus.RUNNING
    assert g.snake.direction == Direction.RIGHT
    assert g.snake.head == Coordinate(8, 8)
    assert g.food.position not in g.snake.body
    assert 1 <= g.food.position.x <= g.width
    assert 1 <= g.food.position.y <= g.height
    assert g.food.position == Coordinate(1, 2)
    assert len(g.snake.body) == 2
    assert g.score == 1

def test_step_with_food_collision_for_win():
    # setup
    g = Game(2, 1, Snake(Coordinate(1, 1), Direction.RIGHT), Food(Coordinate(2, 1), FakeRandom()))
    g.start()

    # execute
    g.step()

    # verify
    assert g.status == GameStatus.WON
    assert g.snake.direction == Direction.RIGHT
    assert g.snake.head == Coordinate(2, 1)
    assert g.food.position == Coordinate(2, 1)
    assert len(g.snake.body) == 2
    assert g.score == 1

def test_reset():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())
    game_id = id(g)
    sn = Snake(Coordinate(12, 12), Direction.UP)
    fd = Food(Coordinate(9, 9), FakeRandom())

    # execute
    g.reset(sn, fd)

    # verify
    assert id(g) == game_id
    assert g.width == 20
    assert g.height == 20
    assert g.status == GameStatus.READY
    assert g.score == 0
    assert g.snake is sn
    assert g.food is fd

def test_reset_invalid():
    # setup
    g = Game(20, 20, sn := BasicSnake(), fd := BasicFood())
    g.start()
    g._score = 5

    # execute
    with pytest.raises(TypeError):
        g.reset(BasicFood(), BasicFood()) # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        g.reset(BasicSnake(), BasicSnake()) # pyright: ignore[reportArgumentType]
    with pytest.raises(ValueError):
        g.reset(Snake(Coordinate(21, 20), Direction.DOWN), BasicFood())
    with pytest.raises(ValueError):
        g.reset(Snake(Coordinate(20, 21), Direction.DOWN), BasicFood())
    with pytest.raises(ValueError):
        g.reset(Snake(Coordinate(0, 20), Direction.DOWN), BasicFood())
    with pytest.raises(ValueError):
        g.reset(Snake(Coordinate(20, 0), Direction.DOWN), BasicFood())
    with pytest.raises(ValueError):
        g.reset(BasicSnake(), Food(Coordinate(21, 20), FakeRandom()))
    with pytest.raises(ValueError):
        g.reset(BasicSnake(), Food(Coordinate(20, 21), FakeRandom()))
    with pytest.raises(ValueError):
        g.reset(BasicSnake(), Food(Coordinate(0, 20), FakeRandom()))
    with pytest.raises(ValueError):
        g.reset(BasicSnake(), Food(Coordinate(20, 0), FakeRandom()))
    with pytest.raises(ValueError):
        g.reset(Snake(Coordinate(5, 5), Direction.RIGHT), Food(Coordinate(5, 5), FakeRandom()))
    with pytest.raises(ValueError):
        s = BasicSnake()
        s._body = [Coordinate(5, 5), Coordinate(5, 5)]
        g.reset(s, BasicFood())

    # verify
    assert g.status == GameStatus.RUNNING
    assert g.score == 5
    assert g.snake is sn
    assert g.food is fd
    assert g.width == 20
    assert g.height == 20

def test_is_valid_move():
    # setup
    g = Game(20, 20, BasicSnake(), BasicFood())

    # execute / verify
    dx, dy = g.snake.direction.value
    assert g._is_valid_move(g.snake.head.translate(dx, dy))
    g.snake._body = [Coordinate(20, 5)]
    assert not g._is_valid_move(g.snake.head.translate(dx, dy))
    g.snake._body = [Coordinate(5, 20)]
    dx, dy = Direction.DOWN.value
    assert not g._is_valid_move(g.snake.head.translate(dx, dy))
    g.snake._body = [Coordinate(1, 5)]
    dx, dy = Direction.LEFT.value
    assert not g._is_valid_move(g.snake.head.translate(dx, dy))
    g.snake._body = [Coordinate(5, 1)]
    dx, dy = Direction.UP.value
    assert not g._is_valid_move(g.snake.head.translate(dx, dy))
    g.snake.grow()
    g.snake._body = [Coordinate(5, 5), Coordinate(6, 5), Coordinate(6, 4), Coordinate(5, 4)]
    dx, dy = Direction.UP.value
    assert not g._is_valid_move(g.snake.head.translate(dx, dy))
    g.snake._growth_pending = 0
    assert g._is_valid_move(g.snake.head.translate(dx, dy))
    g.snake._body = [Coordinate(5, 5), Coordinate(6, 5), Coordinate(6, 4), Coordinate(5, 4), Coordinate(4, 4)]
    assert not g._is_valid_move(g.snake.head.translate(dx, dy))

@pytest.mark.parametrize("start, finish, direction", [
    (Coordinate(19, 19), Coordinate(20, 19), Direction.RIGHT),
    (Coordinate(19, 19), Coordinate(19, 20), Direction.DOWN),
    (Coordinate(2, 2), Coordinate(2, 1), Direction.UP),
    (Coordinate(2, 2), Coordinate(1, 2), Direction.LEFT),
])
def test_moving_into_wall_is_game_over(start, finish, direction):
    # setup
    sn = Snake(start, direction)
    fd = BasicFood()
    g = Game(20, 20, sn, fd)
    g.start()

    # execute
    g.step()
    g.step()

    # verify
    assert g.status == GameStatus.GAME_OVER
    assert g.snake.head == finish
    assert g.score == 0
    assert g.food.position == Coordinate(8, 8)

def test_moving_into_body_is_game_over():
    # setup
    sn = BasicSnake()
    fd = BasicFood()
    g = Game(20, 20, sn, fd)
    g.start()

    sn.grow()
    sn.grow()
    sn.grow()
    sn.grow()
    sn.grow()

    # execute
    g.step()
    g.step()
    sn.direction = Direction.UP
    g.step()
    sn.direction = Direction.LEFT
    g.step()
    sn.direction = Direction.DOWN
    g.step()

    # verify
    assert g.status == GameStatus.GAME_OVER
    assert g.snake.head == Coordinate(6, 4)
    assert g.snake.body == (Coordinate(6, 4), Coordinate(7, 4), Coordinate(7, 5), Coordinate(6, 5), Coordinate(5, 5))
    assert g.snake.will_grow_on_next_move
    assert g.score == 0
    assert g.food.position == Coordinate(8, 8)

def test_moving_into_tail_with_growth_is_game_over():
    # setup
    sn = BasicSnake()
    fd = BasicFood()
    g = Game(20, 20, sn, fd)
    g.start()

    sn.grow()
    sn.grow()
    sn.grow()
    sn.grow()

    # execute
    g.step()
    sn.direction = Direction.UP
    g.step()
    sn.direction = Direction.LEFT
    g.step()
    sn.direction = Direction.DOWN
    g.step()

    # verify
    assert g.status == GameStatus.GAME_OVER
    assert g.snake.head == Coordinate(5, 4)
    assert g.snake.body == (Coordinate(5, 4), Coordinate(6, 4), Coordinate(6, 5), Coordinate(5, 5))
    # this validates moving into tail with growth causes game over as well
    assert g.snake.will_grow_on_next_move
    assert g.score == 0
    assert g.food.position == Coordinate(8, 8)

def test_moving_into_tail_with_no_growth():
    # setup
    sn = BasicSnake()
    fd = BasicFood()
    g = Game(20, 20, sn, fd)
    g.start()

    sn.grow()
    sn.grow()
    sn.grow()

    # execute
    g.step()
    sn.direction = Direction.UP
    g.step()
    sn.direction = Direction.LEFT
    g.step()
    sn.direction = Direction.DOWN
    g.step()

    # verify
    assert g.status == GameStatus.RUNNING
    assert g.snake.head == Coordinate(5, 5)
    assert g.snake.body == (Coordinate(5, 5), Coordinate(5, 4), Coordinate(6, 4), Coordinate(6, 5))
    assert not g.snake.will_grow_on_next_move
    assert g.score == 0
    assert g.food.position == Coordinate(8, 8)

if __name__ == '__main__':
    pytest.main([
        "-vv", "-x", "--tb=short", "-ra",
        "--log-level=DEBUG",
        __file__
    ])

    if cov:
        cov.stop()
        cov.save()
        cov.report(show_missing=True, omit=[
            "src/core/objects/__init__.py",
            "src/core/objects/coordinate.py",
            "src/core/objects/direction.py",
            "src/core/objects/snake.py",
            "src/core/objects/food.py"
        ])
