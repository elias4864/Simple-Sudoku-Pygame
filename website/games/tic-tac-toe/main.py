import asyncio
from pathlib import Path
import random

import pygame


BOARD_SIZE = 456
CELL_SIZE = BOARD_SIZE // 3
SCREEN_SIZE = (520, 600)
BOARD_ORIGIN = (32, 90)
ASSET_DIR = Path(__file__).parent / "assets"
WINNING_LINES = (
    ((0, 0), (0, 1), (0, 2)),
    ((1, 0), (1, 1), (1, 2)),
    ((2, 0), (2, 1), (2, 2)),
    ((0, 0), (1, 1), (2, 2)),
    ((0, 2), (1, 1), (2, 0)),
    ((0, 0), (1, 0), (2, 0)),
    ((0, 1), (1, 1), (2, 1)),
    ((0, 2), (1, 2), (2, 2)),
)


class TicTacToe:
    def __init__(self) -> None:
        self.board = [[None for _ in range(3)] for _ in range(3)]
        self.current_player = random.choice(("X", "O"))
        self.winner: str | None = None
        self.winning_line: tuple[tuple[int, int], ...] | None = None
        self.moves = 0
        self.background = pygame.transform.smoothscale(
            pygame.image.load(str(ASSET_DIR / "Background.png")).convert(),
            (BOARD_SIZE, BOARD_SIZE),
        )
        self.images = {
            "X": pygame.transform.smoothscale(
                pygame.image.load(str(ASSET_DIR / "cross.png")).convert_alpha(),
                (CELL_SIZE, CELL_SIZE),
            ),
            "O": pygame.transform.smoothscale(
                pygame.image.load(str(ASSET_DIR / "circle.png")).convert_alpha(),
                (CELL_SIZE, CELL_SIZE),
            ),
        }

    def place_mark(self, position: tuple[int, int]) -> None:
        if self.winner is not None or self.moves == 9:
            return

        x = position[0] - BOARD_ORIGIN[0]
        y = position[1] - BOARD_ORIGIN[1]
        if not (0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE):
            return

        col, row = x // CELL_SIZE, y // CELL_SIZE
        if self.board[row][col] is not None:
            return

        self.board[row][col] = self.current_player
        self.moves += 1
        self._check_winner()
        if self.winner is None:
            self.current_player = "O" if self.current_player == "X" else "X"

    def _check_winner(self) -> None:
        for line in WINNING_LINES:
            marks = [self.board[row][col] for row, col in line]
            if marks[0] is not None and marks.count(marks[0]) == 3:
                self.winner = marks[0]
                self.winning_line = line
                return

    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        screen.fill((5, 8, 15))
        if self.winner is not None:
            status = f"Player {self.winner} wins! - Enter to restart"
            status_color = (186, 255, 41)
        elif self.moves == 9:
            status = "Draw - Enter to restart"
            status_color = (255, 209, 102)
        else:
            status = f"Player {self.current_player}'s turn"
            status_color = (53, 215, 255)

        label = font.render(status, True, status_color)
        screen.blit(label, label.get_rect(center=(SCREEN_SIZE[0] // 2, 42)))
        screen.blit(self.background, BOARD_ORIGIN)
        board_rect = pygame.Rect(BOARD_ORIGIN, (BOARD_SIZE, BOARD_SIZE))
        pygame.draw.rect(screen, (53, 215, 255), board_rect, width=3)
        for division in (1, 2):
            position = division * CELL_SIZE
            pygame.draw.line(
                screen,
                (53, 215, 255),
                (BOARD_ORIGIN[0] + position, BOARD_ORIGIN[1]),
                (BOARD_ORIGIN[0] + position, BOARD_ORIGIN[1] + BOARD_SIZE),
                3,
            )
            pygame.draw.line(
                screen,
                (53, 215, 255),
                (BOARD_ORIGIN[0], BOARD_ORIGIN[1] + position),
                (BOARD_ORIGIN[0] + BOARD_SIZE, BOARD_ORIGIN[1] + position),
                3,
            )

        for row in range(3):
            for col in range(3):
                mark = self.board[row][col]
                if mark is not None:
                    screen.blit(
                        self.images[mark],
                        (
                            BOARD_ORIGIN[0] + col * CELL_SIZE,
                            BOARD_ORIGIN[1] + row * CELL_SIZE,
                        ),
                    )

        if self.winning_line is not None:
            start_col, start_row = self.winning_line[0]
            end_col, end_row = self.winning_line[-1]
            start = (
                BOARD_ORIGIN[0] + start_col * CELL_SIZE + CELL_SIZE // 2,
                BOARD_ORIGIN[1] + start_row * CELL_SIZE + CELL_SIZE // 2,
            )
            end = (
                BOARD_ORIGIN[0] + end_col * CELL_SIZE + CELL_SIZE // 2,
                BOARD_ORIGIN[1] + end_row * CELL_SIZE + CELL_SIZE // 2,
            )
            pygame.draw.line(screen, (255, 71, 166), start, end, 8)


async def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode(SCREEN_SIZE)
    pygame.display.set_caption("Tic-Tac-Toe")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 30)
    game = TicTacToe()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                game.place_mark(event.pos)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_RETURN:
                    game = TicTacToe()

        game.draw(screen, font)
        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())
