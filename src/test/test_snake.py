################################################################################
# Author: James A. Chase
# Date: 2026-11-27
# File: test_snake.py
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
from src.core.objects import Snake, Direction, Coordinate

def test_init():
    # setup
    pos = Coordinate(5, 5)
    d = Direction.RIGHT

    # execute
    s = Snake(pos, d)

    # verify
    assert s._body == [pos]
    assert s._direction == d
    assert s._growth_pending == 0

def test_init_invalid():
    # setup / execute / verify
    with pytest.raises(TypeError):
        Snake(Direction.LEFT, Coordinate(5, 5)) # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        Snake(Coordinate(5, 5), Coordinate(5, 5)) # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        Snake(Direction.LEFT, Direction.RIGHT) # pyright: ignore[reportArgumentType]

def test_move():
    # setup
    s = Snake(Coordinate(5, 5), Direction.RIGHT)

    # execute
    s.move()

    # verify
    assert s._body == [Coordinate(6, 5)]

def test_multiple_move_no_growth():
    # setup
    s = Snake(Coordinate(5, 5), Direction.RIGHT)

    # execute
    s.move()
    s.move()
    s.move()

    # verify
    assert s._body == [Coordinate(8, 5)]

def test_body():
    # setup
    s = Snake(Coordinate(5, 5), Direction.RIGHT)

    # execute
    body = s.body

    # verify
    assert body == tuple(s._body)
    body += (5, )
    assert body != tuple(s._body)
    with pytest.raises(AttributeError):
        body.append(Coordinate(6, 5)) # pyright: ignore[reportAttributeAccessIssue]

def test_head():
    # setup
    s = Snake(Coordinate(5, 5), Direction.RIGHT)

    # execute
    head = s.head

    # verify
    assert head == Coordinate(5, 5)

def test_grow():
    # setup
    s = Snake(Coordinate(5, 5), Direction.RIGHT)

    # execute
    s.grow()

    # verify
    assert s._growth_pending == 1

def test_grow_then_move():
    # setup
    s = Snake(Coordinate(5, 5), Direction.RIGHT)

    # execute / verify
    s.grow()
    s.move()
    assert s._growth_pending == 0
    assert s.body == (Coordinate(6, 5), Coordinate(5, 5))

    s.move()
    assert s._growth_pending == 0
    assert s.body == (Coordinate(7, 5), Coordinate(6, 5))

def test_multiple_growth():
    # setup
    s = Snake(Coordinate(5, 5), Direction.RIGHT)

    # execute / verify
    s.grow()
    s.grow()
    s.grow()
    assert s._growth_pending == 3
    
    s.move()
    assert s._growth_pending == 2
    assert s.body == (Coordinate(6, 5), Coordinate(5, 5))

    s.move()
    assert s._growth_pending == 1
    assert s.body == (Coordinate(7, 5), Coordinate(6, 5), Coordinate(5, 5))

    s.move()
    assert s._growth_pending == 0
    assert s.body == (Coordinate(8, 5), Coordinate(7, 5), Coordinate(6, 5), Coordinate(5, 5))

def test_direction_property():
    # setup
    s = Snake(Coordinate(5, 5), Direction.RIGHT)

    # execute / verify
    d = s.direction
    assert d == Direction.RIGHT

    # all direction settings...
    s.direction = Direction.LEFT # invalid turn
    assert s.direction == Direction.RIGHT

    s.direction = Direction.UP # normal turn
    assert s.direction == Direction.UP

    s.direction = Direction.DOWN # invalid turn
    assert s.direction == Direction.UP

    s.direction = Direction.LEFT # normal turn
    assert s.direction == Direction.LEFT

    s.direction = Direction.RIGHT # invalid turn
    assert s.direction == Direction.LEFT

    s.direction = Direction.DOWN # normal turn
    assert s.direction == Direction.DOWN

    s.direction = Direction.UP # invalid turn
    assert s.direction == Direction.DOWN

    s.direction = Direction.RIGHT # normal turn
    assert s.direction == Direction.RIGHT

    with pytest.raises(TypeError):
        s.direction = object() # pyright: ignore[reportAttributeAccessIssue]

def test_will_grow_on_next_move():
    # setup
    s = Snake(Coordinate(5, 5), Direction.RIGHT)

    # execute / verify
    assert not s.will_grow_on_next_move

    s.grow()

    assert s.will_grow_on_next_move

def test_all_movement_directions():
    # setup
    s = Snake(Coordinate(5, 5), Direction.RIGHT)

    # execute / verify
    s.move()
    assert s.head == Coordinate(6, 5)

    s.direction = Direction.DOWN
    s.move()
    assert s.head == Coordinate(6, 6)

    s.direction = Direction.LEFT
    s.move()
    assert s.head == Coordinate(5, 6)

    s.direction = Direction.UP
    s.move()
    assert s.head == Coordinate(5, 5)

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
            "src/core/objects/food.py"
        ])
