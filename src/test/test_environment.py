################################################################################
# Author: James A. Chase
# Date: 2026-12-09
# File: test_environment.py
# Description: Tests for the Environment class.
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
        source=["src/ai"],
        branch=True
    )
    cov.exclude("if __name__ == .__main__.:")
    cov.start()

# test imports
from src.ai import Environment, Observation, Action, StepResult

from src.core.objects import Game, Snake, Food, Coordinate, Direction
from src.core.enums import GameStatus

import random

class FakeRandom(random.Random):
    def __init__(self, idx: int = 1):
        self._idx = idx

    def choice(self, seq):
        return seq[self._idx]

class BasicSnake(Snake):
    def __init__(self) -> None:
        super().__init__(Coordinate(5, 5), Direction.RIGHT)

class BasicFood(Food):
    def __init__(self) -> None:
        super().__init__(Coordinate(8, 8), FakeRandom())

class BasicGame(Game):
    def __init__(self):
        super().__init__(
            20, 20,
            BasicSnake(),
            BasicFood()
        )

def factory(calls: list[str]):
    calls.append("factory called")
    return BasicSnake(), BasicFood()

def test_init():
    # setup
    calls = []
    g = BasicGame()
    s = g.snake
    f = g.food
    test_factory = lambda: factory(calls)

    # execute
    env = Environment(g, test_factory)

    # verify
    assert env._game is g
    assert env._factory is test_factory
    assert not env._has_reset
    assert not calls
    assert g.status == GameStatus.READY
    assert g.score == 0
    assert g.snake is s
    assert g.food is f

def test_init_invalid():
    # setup / execute / verify
    with pytest.raises(TypeError):
        Environment(lambda: None, lambda: None) # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        Environment(BasicGame(), BasicGame()) # pyright: ignore[reportArgumentType]

def test_reset():
    # setup
    calls = []
    g = BasicGame()
    s = g.snake
    f = g.food
    env = Environment(g, lambda: factory(calls))

    # execute
    obs = env.reset()

    # verify
    assert env._has_reset
    assert calls == [ "factory called" ]
    assert g.status == GameStatus.RUNNING
    assert g.score == 0
    assert g.snake is not s
    assert g.food is not f
    assert obs == Observation(0, 0, 0, 1, 0, 0, 1)

def test_reset_new_instances_each_time():
    # setup
    calls = []
    g = BasicGame()
    s1 = g.snake
    f1 = g.food
    env = Environment(g, lambda: factory(calls))

    # execute
    env.reset()
    s2 = g.snake
    f2 = g.food
    env.reset()
    s3 = g.snake
    f3 = g.food

    # verify
    assert s1 is not s2
    assert s2 is not s3
    assert s1 is not s3
    assert f1 is not f2
    assert f2 is not f3
    assert f1 is not f3

def test_reset_errors_propagate_no_has_reset():
    # setup
    g = BasicGame()
    env = Environment(g, lambda: (_ for _ in ()).throw(RuntimeError))

    # execute
    with pytest.raises(RuntimeError):
        env.reset()

    # verify
    assert not env._has_reset

def test_reset_bad_factory():
    # setup
    g = BasicGame()
    env = Environment(g, lambda: (BasicFood(), BasicSnake())) # pyright: ignore[reportArgumentType]

    # execute
    with pytest.raises(TypeError):
        env.reset()

    # verify
    assert not env._has_reset

def test_reset_game_reset_failure_does_not_start(monkeypatch):
    # setup
    calls = []
    g = BasicGame()
    env = Environment(g, lambda: factory(calls))
    monkeypatch.setattr(g, "reset", lambda *_: (_ for _ in ()).throw(RuntimeError))

    # execute
    with pytest.raises(RuntimeError):
        env.reset()

    # verify
    assert calls == [ "factory called" ]
    assert not env._has_reset

def test_reset_failure_after_success():
    # setup
    g = BasicGame()
    env = Environment(g, lambda: factory([]))
    env.reset()
    current_game_state = (
        g.snake.body, g.snake.direction, g.food.position, g.score, g.status
    )
    env._factory = lambda: (_ for _ in ()).throw(RuntimeError)

    # execute
    with pytest.raises(RuntimeError):
        env.reset()

    # verify
    assert env._has_reset
    assert (
        g.snake.body, g.snake.direction, g.food.position, g.score, g.status
    ) == current_game_state

def test_step_lifecycle_and_validation():
    # setup
    g = BasicGame()
    env = Environment(g, lambda: factory([]))
    initial_state = (
        g.snake.body, g.snake.direction, g.food.position, g.score, g.status
    )

    # execute / verify
    assert (
        g.snake.body, g.snake.direction, g.food.position, g.score, g.status
    ) == initial_state
    with pytest.raises(RuntimeError): # no reset, error
        env.step(Action.STRAIGHT)

    assert g.snake.head == Coordinate(5, 5)
    assert g.food.position == Coordinate(8, 8)
    assert g.status == GameStatus.READY
    assert g.score == 0

    env.reset()
    with pytest.raises(TypeError): # invalid argument type
        env.step(Direction.RIGHT) # pyright: ignore[reportArgumentType]

    assert g.snake.head == Coordinate(5, 5)
    assert g.food.position == Coordinate(8, 8)
    assert g.status == GameStatus.RUNNING
    assert g.score == 0

    env._game.reset(*factory([]))
    with pytest.raises(RuntimeError): # has reset, game isn't running
        env.step(Action.STRAIGHT)

    assert g.snake.head == Coordinate(5, 5)
    assert g.food.position == Coordinate(8, 8)
    assert g.status == GameStatus.READY
    assert g.score == 0

def test_step_snake_movement(monkeypatch):
    # setup
    calls = []
    g = BasicGame()
    env = Environment(g, lambda: factory([]))
    env.reset()
    curstep = g.step
    monkeypatch.setattr(g, "step", lambda: (calls.append("called"), curstep()))

    # execute
    result = env.step(Action.STRAIGHT)

    # verify
    assert len(calls) == 1
    assert calls == ["called"]
    assert result == StepResult(
        Observation(0, 0, 0, 1, 0, 0, 1),
        0.0,
        False
    )
    assert g.snake.head == Coordinate(6, 5)
    assert g.food.position == Coordinate(8, 8)
    assert g.status == GameStatus.RUNNING
    assert g.score == 0

def test_step_with_food():
    # setup
    s = Snake(Coordinate(7, 8), Direction.RIGHT)
    f = BasicFood()
    g = Game(20, 20, s, f)
    env = Environment(g, lambda: (s, f))
    env.reset()

    # execute
    result = env.step(Action.STRAIGHT)

    # verify
    assert result == StepResult(
        Observation(0, 0, 0, 0, 1, 1, 0),
        1.0,
        False
    )
    assert g.snake.head == Coordinate(8, 8)
    assert g.food.position == Coordinate(1, 2)
    assert g.status == GameStatus.RUNNING
    assert g.score == 1

def test_step_with_win():
    # setup
    s = Snake(Coordinate(1, 1), Direction.RIGHT)
    f = Food(Coordinate(2, 1), FakeRandom())
    g = Game(2, 1, s, f)
    env = Environment(g, lambda: (s, f))
    env.reset()

    # execute
    result = env.step(Action.STRAIGHT)

    # verify
    assert result == StepResult(
        Observation(1, 1, 1, 0, 0, 0, 0),
        1.0,
        True
    )
    assert g.snake.head == Coordinate(2, 1)
    assert g.food.position == Coordinate(2, 1)
    assert g.status == GameStatus.WON
    assert g.score == 1

def test_step_with_turn_and_game_over():
    # setup
    s = Snake(Coordinate(1, 1), Direction.RIGHT)
    f = BasicFood()
    g = Game(20, 20, s, f)
    env = Environment(g, lambda: (s, f))
    env.reset()

    # execute
    result = env.step(Action.TURN_LEFT)

    # verify
    assert result == StepResult(
        Observation(1, 1, 0, 0, 1, 0, 1),
        -1.0,
        True
    )
    assert g.snake.head == Coordinate(1, 1)
    assert g.food.position == Coordinate(8, 8)
    assert g.status == GameStatus.GAME_OVER
    assert g.score == 0

def test_get_observation_no_modify_game_state():
    # setup
    g = BasicGame()
    env = Environment(g, lambda: factory([]))
    current_state = (
        g.snake.body, g.snake.direction, g.food.position, g.score, g.status
    )

    # execute
    obs = env._get_observation()

    # verify
    assert obs == (0, 0, 0, 1, 0, 0, 1)
    assert (
        g.snake.body, g.snake.direction, g.food.position, g.score, g.status
    ) == current_state

@pytest.mark.parametrize("pos, direction, vf, vl, vr, expected", [
    (Coordinate(5, 5), Direction.RIGHT, (1, 0), (0, -1), (0, 1), (0, 0, 0)),
    (Coordinate(1, 1), Direction.RIGHT, (1,0), (0, -1), (0, 1), (0, 1, 0)),
    (Coordinate(1, 1), Direction.UP, (0, -1), (-1, 0), (1, 0), (1, 1, 0)),
    (Coordinate(1, 1), Direction.LEFT, (-1, 0), (0, 1), (0, -1), (1, 0, 1)),
    (Coordinate(1, 1), Direction.DOWN, (0, 1), (1, 0), (-1, 0), (0, 0, 1))
])
def test_get_danger_features(pos, direction, vf, vl, vr, expected):
    # setup
    s = Snake(pos, direction)
    g = Game(20, 20, s, BasicFood())
    env = Environment(g, lambda: factory([]))
    
    # execute
    actual = env._get_danger_features(s.head, vf, vl, vr)

    # verify
    assert actual == expected

@pytest.mark.parametrize("body, will_grow, expected", [
    ( # move into body
        [
            Coordinate(5, 6),
            Coordinate(6, 6),
            Coordinate(6, 5),
            Coordinate(6, 4),
            Coordinate(6, 3)
        ], False, (1, 0, 1)
    ),
    ( # move into tail, no growth
        [
            Coordinate(5, 6),
            Coordinate(6, 6),
            Coordinate(6, 5)
        ], False, (0, 0, 1)
    ),
    (
        [
            Coordinate(5, 6),
            Coordinate(6, 6),
            Coordinate(6, 5)
        ], True, (1, 0, 1)
    )
])
def test_get_danger_features_with_snake_body(body, will_grow, expected):
    # setup
    s = BasicSnake()
    s._body.extend(body)
    g = Game(20, 20, s, BasicFood())
    env = Environment(g, lambda: factory([]))
    if will_grow:
        g.snake.grow()

    # execute
    actual = env._get_danger_features(g.snake.head, (1, 0), (0, -1), (0, 1))

    # verify
    assert actual == expected

TOPLEFT = Coordinate(3, 4)
TOPRIGHT = Coordinate(8, 4)
BOTTOMLEFT = Coordinate(3, 6)
BOTTOMRIGHT = Coordinate(8, 6)

AHEAD_LEFT = (1, 0, 1, 0)
AHEAD_RIGHT = (1, 0, 0, 1)
BEHIND_LEFT = (0, 1, 1, 0)
BEHIND_RIGHT = (0, 1, 0, 1)

@pytest.mark.parametrize("direction, pos, vf, vl, vr, expected", [
    (Direction.RIGHT, TOPRIGHT, (1, 0), (0, -1), (0, 1), AHEAD_LEFT),
    (Direction.RIGHT, TOPLEFT, (1, 0), (0, -1), (0, 1), BEHIND_LEFT),
    (Direction.RIGHT, BOTTOMRIGHT, (1, 0), (0, -1), (0, 1), AHEAD_RIGHT),
    (Direction.RIGHT, BOTTOMLEFT, (1, 0), (0, -1), (0, 1), BEHIND_RIGHT),
    (Direction.UP, TOPLEFT, (0, -1), (-1, 0), (1, 0), AHEAD_LEFT),
    (Direction.UP, BOTTOMLEFT, (0, -1), (-1, 0), (1, 0), BEHIND_LEFT),
    (Direction.UP, TOPRIGHT, (0, -1), (-1, 0), (1, 0), AHEAD_RIGHT),
    (Direction.UP, BOTTOMRIGHT, (0, -1), (-1, 0), (1, 0), BEHIND_RIGHT),
    (Direction.LEFT, BOTTOMLEFT, (-1, 0), (0, 1), (0, -1), AHEAD_LEFT),
    (Direction.LEFT, BOTTOMRIGHT, (-1, 0), (0, 1), (0, -1), BEHIND_LEFT),
    (Direction.LEFT, TOPLEFT, (-1, 0), (0, 1), (0, -1), AHEAD_RIGHT),
    (Direction.LEFT, TOPRIGHT, (-1, 0), (0, 1), (0, -1), BEHIND_RIGHT),
    (Direction.DOWN, BOTTOMRIGHT, (0, 1), (1, 0), (-1, 0), AHEAD_LEFT),
    (Direction.DOWN, TOPRIGHT, (0, 1), (1, 0), (-1, 0), BEHIND_LEFT),
    (Direction.DOWN, BOTTOMLEFT, (0, 1), (1, 0), (-1, 0), AHEAD_RIGHT),
    (Direction.DOWN, TOPLEFT, (0, 1), (1, 0), (-1, 0), BEHIND_RIGHT),
])
def test_get_food_features(direction, pos, vf, vl, vr, expected):
    # setup
    g = Game(20, 20, Snake(Coordinate(5, 5), direction), Food(pos, FakeRandom()))
    env = Environment(g, lambda: factory([]))
    s = g.snake.head
    f = g.food.position
    displacement = (f.x - s.x, f.y - s.y)

    # execute
    actual = env._get_food_features(displacement, vf, vl, vr)

    # verify
    for val in actual:
        assert isinstance(val, int)
        assert not isinstance(val, bool)
        assert val == 0 or val == 1
    assert actual == expected
    assert g.snake.head == s
    assert g.food.position == f

@pytest.mark.parametrize("direction, action, expected", [
    (Direction.RIGHT, Action.STRAIGHT, Direction.RIGHT),
    (Direction.RIGHT, Action.TURN_LEFT, Direction.UP),
    (Direction.RIGHT, Action.TURN_RIGHT, Direction.DOWN),
    (Direction.DOWN, Action.STRAIGHT, Direction.DOWN),
    (Direction.DOWN, Action.TURN_LEFT, Direction.RIGHT),
    (Direction.DOWN, Action.TURN_RIGHT, Direction.LEFT),
    (Direction.LEFT, Action.STRAIGHT, Direction.LEFT),
    (Direction.LEFT, Action.TURN_LEFT, Direction.DOWN),
    (Direction.LEFT, Action.TURN_RIGHT, Direction.UP),
    (Direction.UP, Action.STRAIGHT, Direction.UP),
    (Direction.UP, Action.TURN_LEFT, Direction.LEFT),
    (Direction.UP, Action.TURN_RIGHT, Direction.RIGHT),
])
def test_get_new_direction(direction, action, expected):
    # setup
    g = Game(20, 20, Snake(Coordinate(5, 5), direction), BasicFood())
    env = Environment(g, lambda: factory([]))
    d = g.snake.direction
    assert d == direction

    # execute
    actual = env._get_new_direction(d, action)

    # verify
    assert expected == actual

def test_get_new_direction_invalid_arguments():
    # setup
    g = BasicGame()
    env = Environment(g, lambda: factory([]))

    # execute / verify
    with pytest.raises(TypeError):
        env._get_new_direction(Direction.RIGHT, Direction.RIGHT) # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        env._get_new_direction(Action.STRAIGHT, Action.STRAIGHT) # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        env._get_new_direction(Direction.RIGHT, 2) # pyright: ignore[reportArgumentType]

def test_get_new_direction_unknown_action(monkeypatch):
    # setup
    from enum import Enum
    import src.ai.environment as envmod
    g = BasicGame()
    env = Environment(g, lambda: factory([]))
    members = {m.name: m.value for m in Action}
    members["INVALID"] = 3
    InvalidAction = Enum("InvalidAction", members)
    monkeypatch.setattr(envmod, "Action", InvalidAction)

    # execute / verify
    with pytest.raises(ValueError):
        env._get_new_direction(Direction.RIGHT, InvalidAction.INVALID) # pyright: ignore[reportAttributeAccessIssue]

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
            "src/ai/enums/*",
            "src/ai/types/*",
            "src/ai/__init__.py"
        ])
