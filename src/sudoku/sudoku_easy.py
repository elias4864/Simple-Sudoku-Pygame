from pathlib import Path

import pygame

from main import PROJECT_ROOT

BASE_DIR = Path(__file__).resolve().parent

WIDTH, HEIGHT = 500, 600
GRID_SIZE = 500
DIF = GRID_SIZE // 9

DEFAULT_GRID = [
    [7, 8, 0, 4, 0, 0, 1, 2, 0],
    [6, 0, 0, 0, 7, 5, 0, 0, 9],
    [0, 0, 0, 6, 0, 1, 0, 7, 8],
    [0, 0, 7, 0, 4, 0, 2, 6, 0],
    [0, 0, 1, 0, 5, 0, 9, 3, 0],
    [9, 0, 4, 0, 6, 0, 0, 0, 5],
    [0, 7, 0, 3, 0, 0, 0, 1, 2],
    [1, 2, 0, 0, 0, 7, 4, 0, 0],
    [0, 4, 9, 2, 0, 6, 0, 0, 7],
]


def _find_asset(filename: str, patterns: tuple[str, ...]) -> Path:
    search_roots = [
        PROJECT_ROOT / "assets" / "sounds",
        PROJECT_ROOT / "assets" / "images",
        PROJECT_ROOT / "assets",
        BASE_DIR,
        BASE_DIR / "assets",
        BASE_DIR / "sounds",
        BASE_DIR / "audio",
        BASE_DIR.parent,
    ]
    seen_roots: list[Path] = []
    for root in search_roots:
        resolved = root.resolve()
        if resolved not in seen_roots and resolved.exists():
            seen_roots.append(resolved)

    for root in seen_roots:
        direct = root / filename
        if direct.exists():
            return direct
        for pattern in patterns:
            matches = list(root.rglob(pattern))
            if matches:
                return matches[0]
    return PROJECT_ROOT / "assets" / "sounds" / filename


WELCOME_PATH = _find_asset(
    "Welcome.gif",
    ("*welcome*.gif", "*welcome*.jpg", "*welcome*.jpeg", "*welcome*.png", "*start*.gif", "*start*.png"),
)

CLOCK_CLICK_SOUND_PATH = _find_asset(
    "clock_click.mp3",
    ("*clock*click*.mp3", "*tick*.mp3", "*clock*.mp3", "*clock*click*.wav", "*tick*.wav"),
)


def _empty_grid():
    return [[0 for _ in range(9)] for _ in range(9)]


def _copy_grid(src):
    return [row[:] for row in src]


def draw_box(screen, col, row):
    if not (0 <= col < 9 and 0 <= row < 9):
        return
    x0 = col * DIF
    y0 = row * DIF
    pygame.draw.rect(screen, (255, 0, 0), (x0, y0, DIF, DIF), 4)


def draw_board(screen, grid, font1):
    for row in range(9):
        for col in range(9):
            val = grid[row][col]
            if val != 0:
                pygame.draw.rect(
                    screen,
                    (0, 153, 153),
                    (col * DIF, row * DIF, DIF + 1, DIF + 1),
                )
                text = font1.render(str(val), True, (0, 0, 0))
                screen.blit(text, (col * DIF + 15, row * DIF + 10))

    for i in range(10):
        thick = 7 if i % 3 == 0 else 1
        pygame.draw.line(screen, (0, 0, 0), (0, i * DIF), (GRID_SIZE, i * DIF), thick)
        pygame.draw.line(screen, (0, 0, 0), (i * DIF, 0), (i * DIF, GRID_SIZE), thick)


def raise_error1(screen, font2):
    text = font2.render("KEINE LOESUNG MOEGLICH!", True, (200, 0, 0))
    screen.blit(text, (20, 568))


def raise_error2(screen, font2):
    text = font2.render("Ungueltiger Wert (Konflikt in Zeile/Spalte/Block)", True, (200, 0, 0))
    screen.blit(text, (20, 568))


def valid(grid, row, col, val):
    for i in range(9):
        if grid[row][i] == val or grid[i][col] == val:
            return False
    box_r = (row // 3) * 3
    box_c = (col // 3) * 3
    for r in range(box_r, box_r + 3):
        for c in range(box_c, box_c + 3):
            if grid[r][c] == val:
                return False
    return True


def _find_empty(grid):
    for r in range(9):
        for c in range(9):
            if grid[r][c] == 0:
                return r, c
    return None


def solve(screen, grid, font1):
    empty = _find_empty(grid)
    if empty is None:
        return True
    row, col = empty

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False

    for val in range(1, 10):
        if valid(grid, row, col, val):
            grid[row][col] = val

            screen.fill((255, 255, 255))
            draw_board(screen, grid, font1)
            draw_box(screen, col, row)
            pygame.display.update()
            pygame.time.delay(15)

            if solve(screen, grid, font1):
                return True

            grid[row][col] = 0
            screen.fill((255, 255, 255))
            draw_board(screen, grid, font1)
            draw_box(screen, col, row)
            pygame.display.update()
            pygame.time.delay(25)

    return False


def instruction(screen, font2):
    text1 = font2.render("D: Default | R: Leer | Backspace/0: Loeschen", True, (0, 0, 0))
    text2 = font2.render("1-9: Zahl setzen | ENTER: Solver visualisieren", True, (0, 0, 0))
    screen.blit(text1, (20, 515))
    screen.blit(text2, (20, 538))


def result(screen, font2):
    text = font2.render("FERTIG! Druecke R oder D", True, (0, 120, 0))
    screen.blit(text, (20, 568))


def play_sudoku_board():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("SUDOKU BOARD GAME")

    if WELCOME_PATH.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp"} and WELCOME_PATH.exists():
        try:
            pygame.display.set_icon(pygame.image.load(str(WELCOME_PATH)))
        except pygame.error:
            pass

    font1 = pygame.font.SysFont("comicsans", 40)
    font2 = pygame.font.SysFont("comicsans", 20)
    clock = pygame.time.Clock()

    grid = _copy_grid(DEFAULT_GRID)
    selected_col, selected_row = 0, 0
    has_selection = True
    solved = False
    error_msg = ""

    key_to_val = {
        pygame.K_1: 1, pygame.K_KP1: 1,
        pygame.K_2: 2, pygame.K_KP2: 2,
        pygame.K_3: 3, pygame.K_KP3: 3,
        pygame.K_4: 4, pygame.K_KP4: 4,
        pygame.K_5: 5, pygame.K_KP5: 5,
        pygame.K_6: 6, pygame.K_KP6: 6,
        pygame.K_7: 7, pygame.K_KP7: 7,
        pygame.K_8: 8, pygame.K_KP8: 8,
        pygame.K_9: 9, pygame.K_KP9: 9,
    }

    run = True
    while run:
        screen.fill((255, 255, 255))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                if pos[1] < GRID_SIZE:
                    selected_col = int(pos[0] // DIF)
                    selected_row = int(pos[1] // DIF)
                    has_selection = True
                    error_msg = ""
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    run = False
                elif event.key == pygame.K_LEFT:
                    selected_col = max(0, selected_col - 1)
                    has_selection = True
                elif event.key == pygame.K_RIGHT:
                    selected_col = min(8, selected_col + 1)
                    has_selection = True
                elif event.key == pygame.K_UP:
                    selected_row = max(0, selected_row - 1)
                    has_selection = True
                elif event.key == pygame.K_DOWN:
                    selected_row = min(8, selected_row + 1)
                    has_selection = True
                elif event.key in (pygame.K_BACKSPACE, pygame.K_DELETE, pygame.K_0, pygame.K_KP0):
                    grid[selected_row][selected_col] = 0
                    solved = False
                    error_msg = ""
                elif event.key in key_to_val:
                    val = key_to_val[event.key]
                    grid[selected_row][selected_col] = 0
                    if valid(grid, selected_row, selected_col, val):
                        grid[selected_row][selected_col] = val
                        error_msg = ""
                    else:
                        error_msg = "invalid"
                    solved = False
                elif event.key == pygame.K_RETURN:
                    error_msg = ""
                    if solve(screen, grid, font1):
                        solved = True
                    else:
                        error_msg = "unsolvable"
                elif event.key == pygame.K_r:
                    solved = False
                    error_msg = ""
                    grid = _empty_grid()
                elif event.key == pygame.K_d:
                    solved = False
                    error_msg = ""
                    grid = _copy_grid(DEFAULT_GRID)

        draw_board(screen, grid, font1)
        if has_selection:
            draw_box(screen, selected_col, selected_row)
        instruction(screen, font2)

        if error_msg == "unsolvable":
            raise_error1(screen, font2)
        elif error_msg == "invalid":
            raise_error2(screen, font2)
        elif solved:
            result(screen, font2)

        pygame.display.update()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    play_sudoku_board()