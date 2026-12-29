import random
import sys
import pygame

# Screen & Grid
WIDTH, HEIGHT = 800, 600
GRID_SIZE = 25
COLS = WIDTH // GRID_SIZE
ROWS = HEIGHT // GRID_SIZE

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (45, 45, 45)
RED = (255, 60, 60)
BLUE = (60, 130, 255)
GREEN = (60, 220, 100)
COLORS = [RED, BLUE, GREEN]

SHAPES = [
    [
        [".....", ".....", ".....", "OOOO.", "....."],
        [".....", "..O..", "..O..", "..O..", "..O.."],
    ],
    [
        [".....", ".....", "..O..", ".OOO.", "....."],
        [".....", "..O..", ".OO..", "..O..", "....."],
        [".....", ".....", ".OOO.", "..O..", "....."],
        [".....", "..O..", "..OO.", "..O..", "....."],
    ],
    [
        [".....", ".....", "..OO.", ".OO..", "....."],
        [".....", ".....", ".OO..", "..OO.", "....."],
        [".....", ".O...", ".OO..", "..O..", "....."],
        [".....", "..O..", ".OO..", ".O...", "....."],
    ],
    [
        [".....", "..O..", "..O..", "..OO.", "....."],
        [".....", "...O.", ".OOO.", ".....", "....."],
        [".....", ".OO..", "..O..", "..O..", "....."],
        [".....", ".....", ".OOO.", ".O...", "....."],
    ],
]


class Tetromino:
    def __init__(self, x: int, y: int, shape: list[list[str]]):
        self.x = x
        self.y = y
        self.shape = shape
        self.color = random.choice(COLORS)
        self.rotation = 0


class Tetris:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.grid: list[list[int | tuple[int, int, int]]] = []
        self.current_piece: Tetromino
        self.game_over = False
        self.score = 0
        self.reset()

    def reset(self) -> None:
        self.grid = [[0 for _ in range(self.width)] for _ in range(self.height)]
        self.current_piece = self.new_piece()
        self.game_over = False
        self.score = 0

    def new_piece(self) -> Tetromino:
        shape = random.choice(SHAPES)
        return Tetromino(self.width // 2 - 2, 0, shape)

    def valid_move(self, piece: Tetromino, dx: int, dy: int, d_rot: int) -> bool:
        rot_index = (piece.rotation + d_rot) % len(piece.shape)
        matrix = piece.shape[rot_index]
        for i, row in enumerate(matrix):
            for j, cell in enumerate(row):
                if cell != "O":
                    continue
                nx = piece.x + j + dx
                ny = piece.y + i + dy
                if nx < 0 or nx >= self.width or ny >= self.height:
                    return False
                if ny >= 0 and self.grid[ny][nx] != 0:
                    return False
        return True

    def clear_lines(self) -> int:
        remaining = [row for row in self.grid if any(cell == 0 for cell in row)]
        cleared = self.height - len(remaining)
        for _ in range(cleared):
            remaining.insert(0, [0 for _ in range(self.width)])
        self.grid = remaining
        return cleared

    def lock_piece(self, piece: Tetromino) -> int:
        matrix = piece.shape[piece.rotation % len(piece.shape)]
        for i, row in enumerate(matrix):
            for j, cell in enumerate(row):
                if cell == "O":
                    ny = piece.y + i
                    nx = piece.x + j
                    if 0 <= ny < self.height and 0 <= nx < self.width:
                        self.grid[ny][nx] = piece.color
                    else:
                        self.game_over = True

        lines_cleared = self.clear_lines()
        self.score += lines_cleared * 100
        self.current_piece = self.new_piece()
        if not self.valid_move(self.current_piece, 0, 0, 0):
            self.game_over = True
        return lines_cleared

    def update(self) -> None:
        if self.game_over:
            return
        if self.valid_move(self.current_piece, 0, 1, 0):
            self.current_piece.y += 1
        else:
            self.lock_piece(self.current_piece)

    def draw(self, screen: pygame.Surface) -> None:
        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                rect = (x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE - 1, GRID_SIZE - 1)
                pygame.draw.rect(screen, cell if cell else GRAY, rect, 0 if cell else 1)

        if self.current_piece and not self.game_over:
            matrix = self.current_piece.shape[self.current_piece.rotation % len(self.current_piece.shape)]
            for i, row in enumerate(matrix):
                for j, cell in enumerate(row):
                    if cell == "O":
                        nx = self.current_piece.x + j
                        ny = self.current_piece.y + i
                        if ny >= 0:
                            rect = (nx * GRID_SIZE, ny * GRID_SIZE, GRID_SIZE - 1, GRID_SIZE - 1)
                            pygame.draw.rect(screen, self.current_piece.color, rect)

    def main(self) -> None:
        pygame.init()
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Tetris")
        clock = pygame.time.Clock()
        score_font = pygame.font.Font(None, 36)
        gameover_font = pygame.font.Font(None, 48)

        fall_time = 0
        fall_speed = 500  # ms pro Feld

        while True:
            dt = clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                    if self.game_over:
                        if event.key == pygame.K_r:
                            self.reset()
                            fall_time = 0
                        continue

                    if event.key == pygame.K_LEFT and self.valid_move(self.current_piece, -1, 0, 0):
                        self.current_piece.x -= 1
                    elif event.key == pygame.K_RIGHT and self.valid_move(self.current_piece, 1, 0, 0):
                        self.current_piece.x += 1
                    elif event.key == pygame.K_DOWN and self.valid_move(self.current_piece, 0, 1, 0):
                        self.current_piece.y += 1
                    elif event.key == pygame.K_UP and self.valid_move(self.current_piece, 0, 0, 1):
                        self.current_piece.rotation = (self.current_piece.rotation + 1) % len(
                            self.current_piece.shape
                        )
                    elif event.key == pygame.K_SPACE:
                        while self.valid_move(self.current_piece, 0, 1, 0):
                            self.current_piece.y += 1
                        self.lock_piece(self.current_piece)

            fall_time += dt
            if fall_time >= fall_speed:
                self.update()
                fall_time = 0

            screen.fill(BLACK)
            self.draw(screen)

            score_surf = score_font.render(f"Score: {self.score}", True, WHITE)
            screen.blit(score_surf, (10, 10))

            if self.game_over:
                go_surf = gameover_font.render("Game Over - R for Restart", True, RED)
                screen.blit(go_surf, (WIDTH // 2 - go_surf.get_width() // 2, HEIGHT // 2 - 24))

            pygame.display.flip()


def run_tetris() -> None:
    Tetris(COLS, ROWS).main()


if __name__ == "__main__":
    run_tetris()