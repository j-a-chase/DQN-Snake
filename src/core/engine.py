################################################################################
# Author: James A. Chase
# Date: 2026-10-27
# File: engine.py
# Description: Core engine for the AI Snake game, handling game logic, updates,
#              and rendering.
################################################################################

# imports
from .helpers import Colors, draw_square
from .objects import Game, Direction, Coordinate
from .enums import GameStatus

from typing import Optional, Final
import pygame

TILE_SIZE: Final[int] = 20
FPS: Final[int] = 120
MOVE_MS: Final[int] = 100 # ten cps (cells / second)
HUD_HEIGHT: Final[int] = 50 # px

class GameExit(Exception): ...

class Engine:
    """
    Core engine class for the AI Snake game.
    Handles game logic, updates, and rendering.
    """
    def __init__(
            self,
            game: Game
        ) -> None:
        """
        Initializer for the Engine class.

        :param game: The defined Game instance for simulation.
        :type game: Game
        """
        if not isinstance(game, Game):
            raise TypeError("Invalid argument type for Engine")

        self._game = game
        self._bg = Colors.DARK_BG_COLOR
        self._fg = Colors.DARK_TXT_COLOR

        self._pending_direction: Optional[Direction] = None
        self._previous_body = game.snake.body

    def run(self) -> None:
        """
        Runs the main game loop, handling updates and rendering.
        """
        pygame.init()
        pygame.display.set_caption("DQN Snake")
        screen = pygame.display.set_mode((
            self._game.width * TILE_SIZE,
            self._game.height * TILE_SIZE + HUD_HEIGHT
        ))  # set up the game window

        try:
            # create a clock object to control the game speed
            clock = pygame.Clock()
            # cache the game font
            self._font = pygame.font.SysFont("Segoe UI Semibold", TILE_SIZE)

            accumulator: float = 0.0
            while True:
                try:
                    self._update()
                except GameExit:
                    return
                tick = clock.tick(FPS)
                
                if self._game.status == GameStatus.RUNNING:
                    accumulator += tick
                    while accumulator >= MOVE_MS:
                        if self._pending_direction:
                            self._game.snake.direction = self._pending_direction
                            self._pending_direction = None

                        self._previous_body = self._game.snake.body
                        self._game.step()
                        accumulator -= MOVE_MS
                        if self._game.status != GameStatus.RUNNING:
                            accumulator = 0
                            self._previous_body = self._game.snake.body
                            break
                
                self._render(screen, accumulator / MOVE_MS)
        finally:
            pygame.quit()

    def _update(self) -> None:
        """
        Updates the game state.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                raise GameExit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    raise GameExit()

            if self._game.status == GameStatus.RUNNING:
                if event.type == pygame.KEYDOWN:
                    candidate = None
                    match event.key:
                        case pygame.K_LEFT:
                            candidate = Direction.LEFT
                        case pygame.K_UP:
                            candidate = Direction.UP
                        case pygame.K_RIGHT:
                            candidate = Direction.RIGHT
                        case pygame.K_DOWN:
                            candidate = Direction.DOWN
                        case _:
                            candidate = None

                    if candidate:
                        x, y = self._game.snake.direction.value
                        nx, ny = candidate.value
                        if not (-x == nx and -y == ny):
                            self._pending_direction = candidate

            if self._game.status == GameStatus.READY:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self._game.start()

    def _render(self, screen: pygame.Surface, alpha: float) -> None:
        """
        Renders the game on the provided surface.

        :param screen: The Surface to render on.
        :type screen: pygame.Surface
        :param alpha: The interpolation factor
        :type alpha: float
        """
        screen.fill(self._bg.value)

        # Draw the Game Title at the top of the screen, left aligned, offset
        title_text = self._font.render("DQN Snake", True, self._fg.value)
        screen.blit(title_text, (TILE_SIZE, TILE_SIZE // 2))

        # Draw the score opposite the title with offset
        score_text = self._font.render(f"Score: {self._game.score}", True, self._fg.value)
        screen.blit(score_text, (self._game.width * TILE_SIZE - HUD_HEIGHT * 2, TILE_SIZE // 2))

        # Draw game area
        draw_square(
            screen,
            Colors.GRASS,
            0,
            HUD_HEIGHT,
            self._game.width * self._game.height * TILE_SIZE * TILE_SIZE
        )

        # Draw game objects
        grew = len(self._game.snake.body) > len(self._previous_body)
        for idx, seg in enumerate(self._game.snake.body):
            index = max(0, idx-1) if grew else idx
            prev = self._previous_body[index]
            x, y = self._interpolate_position(seg, prev, alpha)
            draw_square(
                screen,
                Colors.SNAKE,
                x,
                y + HUD_HEIGHT,
                TILE_SIZE
            )
        food = self._game.food
        draw_square(
            screen,
            Colors.FOOD,
            (food.position.x - 1) * TILE_SIZE,
            (food.position.y - 1) * TILE_SIZE + HUD_HEIGHT,
            TILE_SIZE
        )

        # draw game over text over the ending game state
        msg = self._font.render("", True, self._fg.value)
        match self._game.status:
            case GameStatus.READY:
                msg = self._font.render("Press 'Space' to play!", True, self._fg.value)
            case GameStatus.GAME_OVER:
                msg = self._font.render("Game Over!", True, self._fg.value)
            case GameStatus.WON:
                msg = self._font.render("You Win!", True, self._fg.value)
            case _: ...

        if self._game.status != GameStatus.RUNNING:
            screen.blit(msg, msg.get_rect(center=(
                (self._game.width * TILE_SIZE + TILE_SIZE) // 2,
                (self._game.height * TILE_SIZE + HUD_HEIGHT) // 3
            )))

        pygame.display.flip()  # Update the display with the rendered frame

    def _interpolate_position(
            self, current: Coordinate, previous: Coordinate, alpha: float
        ) -> tuple[int, int]:
        """
        Interpolates the Snake's position for smooth rendering during movement.

        :param current: The current Snake position
        :type current: Coordinate
        :param previous: The previous Snake position
        :type previous: Coordinate
        :param alpha: The interpolation factor
        :type alpha: float
        """
        px = (previous.x - 1) * TILE_SIZE
        cx = (current.x - 1) * TILE_SIZE
        py = (previous.y - 1) * TILE_SIZE
        cy = (current.y - 1) * TILE_SIZE
        return (
            round(px + alpha * (cx - px)),
            round(py + alpha * (cy - py))
        )

if __name__ == '__main__':
    assert False, "This file is not intended to be run directly."
