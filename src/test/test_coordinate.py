################################################################################
# Author: James A. Chase
# Date: 2026-11-28
# File: test_coordinate.py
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
from src.core.objects import Coordinate

def test_init():
    # setup
    x = 5
    y = 5

    # exercise
    c = Coordinate(x, y)

    # verify
    assert c.x == x
    assert c.y == y

def test_init_invalid():
    # setup / execute / verify
    with pytest.raises(TypeError):
        Coordinate(5.5, 5.5) # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        Coordinate("5", 5) # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        Coordinate(5, "5") # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        Coordinate(5, 5.5) # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        Coordinate(5.5, 5) # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        Coordinate(True, 5) # pyright: ignore[reportArgumentType]
    with pytest.raises(TypeError):
        Coordinate(5, False) # pyright: ignore[reportArgumentType]

def test_equality():
    # setup
    c1 = Coordinate(5, 5)
    c2 = Coordinate(5, 5)
    c3 = Coordinate(6, 5)
    c4 = Coordinate(5, 6)

    # execute / verify
    assert c1 == c2
    assert c1 != c3
    assert c1 != c4

def test_hash():
    # setup
    c1 = Coordinate(5, 5)
    c2 = Coordinate(5, 5)
    assert c1 == c2

    # execute / verify
    assert hash(c1) == hash(c2)
    cset = {c1, c2}
    assert c1 in cset
    assert c2 in cset
    cset.add(c1)
    assert cset == {c1, c2}

def test_immutable():
    # setup
    c = Coordinate(5, 5)

    # execute / verify
    with pytest.raises(AttributeError):
        c.x = 8 # pyright: ignore[reportAttributeAccessIssue]
    assert c.x == 5

def test_translate():
    # setup
    c = Coordinate(5, 5)

    # exercise
    result = c.translate(3, 4)

    # verify
    assert result == Coordinate(8, 9)

def test_translate_with_booleans():
    # setup
    c = Coordinate(5, 5)

    # exercise / verify
    with pytest.raises(TypeError):
        c.translate(True)
    with pytest.raises(TypeError):
        c.translate(1, False)

def test_translate_defaults():
    # setup
    c = Coordinate(5, 5)

    # exercise
    result1 = c.translate(dx=1)
    result2 = c.translate(dy=1)

    # verify
    assert result1 == Coordinate(6, 5)
    assert result2 == Coordinate(5, 6)

def test_translate_negative():
    # setup
    c = Coordinate(5, 5)

    # exercise
    result = c.translate(-1, -1)

    # verify
    assert result == Coordinate(4, 4)

def test_translate_original_unchanged():
    # setup
    c = Coordinate(5, 5)

    # exercise
    c.translate(3, 4)

    # verify
    assert c == Coordinate(5, 5)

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
            "src/core/objects/food.py",
            "src/core/objects/direction.py",
            "src/core/objects/snake.py"
        ])
