################################################################################
# Author: James A. Chase
# Date: 2026-11-28
# File: test_food.py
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
from src.core.objects import Food, Coordinate

import random

def test_init():
    # setup
    pos = Coordinate(8, 8)
    rng = random.Random(0)

    # execute
    f = Food(pos, rng)

    # verify
    assert f._position == pos
    assert f._rng == rng

def test_init_invalid():
    with pytest.raises(TypeError):
        Food(random.Random(0), Coordinate(8, 8)) # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        Food(Coordinate(8, 8), Coordinate(8, 8)) # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        Food(random.Random(0), random.Random(0)) # pyright: ignore[reportArgumentType]

def test_position():
    # setup
    f = Food(Coordinate(8, 8), random.Random(0))

    # execute
    pos = f.position

    # verify
    assert pos == Coordinate(8, 8)

def test_relocate_single_position():
    # setup
    f = Food(Coordinate(8, 8), random.Random(0))

    # execute
    result = f.relocate([Coordinate(5, 5)])

    # verify
    assert result
    assert f.position == Coordinate(5, 5)

def test_relocate_empty_positions():
    # setup
    f = Food(Coordinate(8, 8), random.Random(0))

    # execute
    result = f.relocate([])

    # verify
    assert not result
    assert f.position == Coordinate(8, 8)

def test_relocate_invalid_positions():
    # setup
    f = Food(Coordinate(8, 8), random.Random(0))

    # execute / verify
    with pytest.raises(TypeError):
        f.relocate({Coordinate(5, 5)}) # pyright: ignore[reportArgumentType]
    assert f.position == Coordinate(8, 8)

    with pytest.raises(TypeError):
        f.relocate([Coordinate(5, 5), "not a coordinate"]) # pyright: ignore[reportArgumentType]
    assert f.position == Coordinate(8, 8)

def test_relocate_deterministic():
    # setup
    f = Food(Coordinate(8, 8), random.Random(123))

    # execute
    result = f.relocate([Coordinate(5, 5), Coordinate(6, 6), Coordinate(7, 7)])

    # verify
    assert result
    assert f.position == Coordinate(5, 5)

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
            "src/core/objects/snake.py"
        ])
