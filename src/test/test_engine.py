################################################################################
# Author: James A. Chase
# Date: 2026-12-05
# File: test_engine.py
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
        source=["src/core"],
        branch=True
    )
    cov.exclude("if __name__ == .__main__.:")
    cov.start()

# test imports
from src.core import Engine, GameExit
from src.core.objects import Game, Snake, Food, Coordinate, Direction
from src.core.helpers import Colors
from src.core.enums import GameStatus

import pygame
import random
import os

@pytest.fixture(scope="session")
def pygame_surface():
    pygame.init()
    surface = pygame.Surface((800, 600))

    yield surface

    pygame.quit()

class FakeRandom(random.Random):
    def __init__(self, idx: int = 1):
        self._idx = idx

    def choice(self, seq):
        return seq[self._idx]

class BasicGame(Game):
    def __init__(self):
        super().__init__(
            20, 20,
            Snake(Coordinate(5, 5), Direction.RIGHT),
            Food(Coordinate(8, 8), FakeRandom())
        )

def test_init():
    # setup
    g = BasicGame()

    # execute
    e = Engine(g)

    # verify
    assert e._game is g
    assert e._bg == Colors.DARK_BG_COLOR
    assert e._fg == Colors.DARK_TXT_COLOR
    assert e._pending_direction is None

def test_init_invalid():
    # setup / execute / verify
    with pytest.raises(TypeError):
        Engine(object()) # pyright: ignore[reportArgumentType]

def test_update_start_game(monkeypatch):
    # setup
    calls = []
    def fake_events():
        return [pygame.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE})]
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    g = BasicGame()
    org_start = g.start
    g.start = lambda: (calls.append("Game.start"), org_start())[0]
    e = Engine(g)
    monkeypatch.setattr(pygame.event, "get", lambda: fake_events())

    # execute
    e._update()

    # verify
    assert len(calls) == 1
    assert calls == ["Game.start"]
    assert e._game.status == GameStatus.RUNNING

def test_update_start_game_not_space(monkeypatch):
    # setup
    calls = []
    def fake_events():
        return [pygame.Event(pygame.KEYDOWN, {"key": pygame.K_UP})]
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    g = BasicGame()
    org_start = g.start
    g.start = lambda: (calls.append("Game.start"), org_start())[0]
    e = Engine(g)
    monkeypatch.setattr(pygame.event, "get", lambda: fake_events())

    # execute
    e._update()

    # verify
    assert len(calls) == 0
    assert e._game.status == GameStatus.READY

def test_update_while_running_move_right(monkeypatch):
    # setup
    def fake_events():
        return [
            pygame.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE}),
            pygame.Event(pygame.KEYDOWN, {"key": pygame.K_UP}),
            pygame.Event(pygame.KEYDOWN, {"key": pygame.K_DOWN}),
            pygame.Event(pygame.KEYDOWN, {"key": pygame.K_LEFT}),
            pygame.Event(pygame.KEYDOWN, {"key": pygame.K_RIGHT}),
            pygame.Event(pygame.KEYDOWN, {"key": pygame.K_r}),
            pygame.Event(pygame.MOUSEBUTTONDOWN)
        ]
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    g = BasicGame()
    e = Engine(g)
    monkeypatch.setattr(pygame.event, "get", lambda: fake_events())

    # execute
    e._update()

    # verify
    assert e._game.status == GameStatus.RUNNING
    assert e._pending_direction == Direction.RIGHT

def test_update_while_running_opposite_moves_prevented(monkeypatch):
    # setup
    def fake_events():
        return [
            pygame.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE}),
            pygame.Event(pygame.KEYDOWN, {"key": pygame.K_UP}),
            pygame.Event(pygame.KEYDOWN, {"key": pygame.K_LEFT}) # should not apply since current direction is RIGHT
        ]
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    g = BasicGame()
    e = Engine(g)
    monkeypatch.setattr(pygame.event, "get", lambda: fake_events())

    # execute
    e._update()

    # verify
    assert e._game.status == GameStatus.RUNNING
    assert e._pending_direction == Direction.UP

def test_update_exit_conditions(monkeypatch):
    # setup
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    g = BasicGame()
    e = Engine(g)
    monkeypatch.setattr(pygame.event, "get", lambda: [
        pygame.Event(pygame.KEYDOWN, {"key": pygame.K_ESCAPE})
    ])

    # execute / verify
    with pytest.raises(GameExit):
        e._update()
    
    monkeypatch.setattr(pygame.event, "get", lambda: [
        pygame.Event(pygame.QUIT)
    ])

    with pytest.raises(GameExit):
        e._update()

@pytest.mark.parametrize("status, expected", [
    (GameStatus.READY, "Press 'Space' to play!"),
    (GameStatus.RUNNING, None),
    (GameStatus.GAME_OVER, "Game Over!"),
    (GameStatus.WON, "You Win!")
])
def test_render(status, expected, pygame_surface, monkeypatch):
    # setup
    calls = []
    class FakeFont(pygame.Font):
        def render(self, text, *_, **__) -> pygame.Surface:
            calls.append(text)
            return pygame_surface
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    g = BasicGame()
    g._status = status
    e = Engine(g)
    e._font = FakeFont()
    monkeypatch.setattr(pygame.display, "flip", lambda: None)

    # execute
    e._render(pygame_surface, 0.0)

    # verify
    if expected:
        assert len(calls) == 4
        assert calls[-1] == expected
    else:
        assert len(calls) == 3
        assert calls[-1] == ''
    assert g.snake.direction == Direction.RIGHT
    assert g.snake.body == (Coordinate(5, 5),)
    assert g.snake.head == Coordinate(5, 5)
    assert not g.snake.will_grow_on_next_move
    assert g.food.position == Coordinate(8, 8)
    assert g.width == 20
    assert g.height == 20
    assert g.score == 0
    assert g.status == status

def test_run(monkeypatch):
    # setup
    class FakeClock:
        def __init__(self):
            self.flag = False
        def tick(self, *_, **__):
            if not self.flag:
                self.flag = True
                return 0
            return 202
    idx = 0
    def handle_events():
        nonlocal idx
        idx += 1
        if idx == 4:
            raise GameExit()
        return None
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    g = BasicGame()
    g.start()
    e = Engine(g)
    e._update = handle_events
    e._render = lambda screen, alpha: None
    monkeypatch.setattr("pygame.Clock", lambda *_, **__: FakeClock())

    e._pending_direction = Direction.DOWN
    e._game.snake._body = [Coordinate(5, 19)]

    # execute
    e.run()

    # verify
    assert e._game.snake.head == Coordinate(5, 20)
    assert e._game.status == GameStatus.GAME_OVER

@pytest.mark.parametrize("p, c, a, expected", [
    (Coordinate(1, 1), Coordinate(2, 1), 0.0, (0, 0)),
    (Coordinate(1, 1), Coordinate(2, 1), 0.5, (10, 0)),
    (Coordinate(1, 1), Coordinate(2, 1), 1.0, (20, 0)),
    (Coordinate(1, 1), Coordinate(1, 2), 0.5, (0, 10))
])
def test_interpolation_position(p, c, a, expected):
    # setup
    g = BasicGame()
    e = Engine(g)

    # execute
    result = e._interpolate_position(c, p, a)

    # verify
    assert result == expected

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
            "src/core/enums/*",
            "src/core/helpers/*",
            "src/core/objects/*",
            "src/core/__init__.py"
        ])
