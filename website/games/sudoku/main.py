
# NEU: asyncio wird für die asynchrone Ausführung in Pygbag benötigt.
import asyncio

import pygame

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


def empty_grid():
    return [[0 for _ in range(9)] for _ in range(9)]


def copy_grid(src):
    return [row[:] for row in src]


def draw_box(screen, x, y):
    if not (0 <= x < 9 and 0 <= y < 9):
        return

    for i in range(2):
        pygame.draw.line(
            screen, (255, 0, 0),
            (x * DIF - 3, (y + i) * DIF),
            (x * DIF + DIF + 3, (y + i) * DIF),
            7,
        )
        pygame.draw.line(
            screen, (255, 0, 0),
            ((x + i) * DIF, y * DIF),
            ((x + i) * DIF, y * DIF + DIF),
            7,
        )


def draw_board(screen, grid, font1):
    for i in range(9):
        for j in range(9):
            if grid[i][j] != 0:
                pygame.draw.rect(
                    screen, (0, 153, 153),
                    (i * DIF, j * DIF, DIF + 1, DIF + 1),
                )
                text = font1.render(str(grid[i][j]), True, (0, 0, 0))
                screen.blit(text, (i * DIF + 15, j * DIF + 15))

    for i in range(10):
        thick = 7 if i % 3 == 0 else 1
        pygame.draw.line(
            screen, (0, 0, 0),
            (0, i * DIF), (GRID_SIZE, i * DIF), thick
        )
        pygame.draw.line(
            screen, (0, 0, 0),
            (i * DIF, 0), (i * DIF, GRID_SIZE), thick
        )


def draw_val(screen, font1, x, y, val):
    text = font1.render(str(val), True, (0, 0, 0))
    screen.blit(text, (x * DIF + 15, y * DIF + 15))


def raise_error1(screen, font1):
    text = font1.render("WRONG !!!", True, (0, 0, 0))
    screen.blit(text, (20, 570))


def raise_error2(screen, font1):
    text = font1.render("Wrong !!! Not a valid Key", True, (0, 0, 0))
    screen.blit(text, (20, 570))


def valid(grid, row, col, val):
    for i in range(9):
        if grid[row][i] == val:
            return False
        if grid[i][col] == val:
            return False

    box_r = (row // 3) * 3
    box_c = (col // 3) * 3

    for r in range(box_r, box_r + 3):
        for c in range(box_c, box_c + 3):
            if grid[r][c] == val:
                return False

    return True


# GEÄNDERT: solve ist jetzt asynchron.
async def solve(screen, grid, font1, row=0, col=0):
    while row < 9 and grid[row][col] != 0:
        col += 1
        if col == 9:
            col = 0
            row += 1

    if row == 9:
        return True

    for number in range(1, 10):
        if valid(grid, row, col, number):
            grid[row][col] = number

            screen.fill((255, 255, 255))
            draw_board(screen, grid, font1)
            draw_box(screen, row, col)
            pygame.display.update()

            # NEU: Ersetzt pygame.time.delay().
            await asyncio.sleep(0.02)

            # GEÄNDERT: Rekursiver Aufruf benötigt await.
            if await solve(screen, grid, font1, row, col):
                return True

            grid[row][col] = 0

            screen.fill((255, 255, 255))
            draw_board(screen, grid, font1)
            draw_box(screen, row, col)
            pygame.display.update()

            # NEU: Browserfreundliche Wartezeit.
            await asyncio.sleep(0.02)

    return False


def instruction(screen, font2):
    text1 = font2.render(
        "PRESS D TO RESET TO DEFAULT / R TO EMPTY",
        True, (0, 0, 0)
    )
    text2 = font2.render(
        "ENTER VALUES AND PRESS ENTER TO VISUALIZE",
        True, (0, 0, 0)
    )
    screen.blit(text1, (20, 520))
    screen.blit(text2, (20, 540))


def result(screen, font1):
    text = font1.render("FINISHED PRESS R or D", True, (0, 0, 0))
    screen.blit(text, (20, 570))


# GEÄNDERT: Hauptfunktion ist jetzt asynchron.
async def play_sudoku_board():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("SUDOKU SOLVER USING BACKTRACKING")

    font1 = pygame.font.SysFont("comicsans", 40)
    font2 = pygame.font.SysFont("comicsans", 20)
    clock = pygame.time.Clock()

    grid = copy_grid(DEFAULT_GRID)

    x, y = 0, 0
    val = 0
    flag1 = 0
    flag2 = 0
    rs = 0
    error = 0
    run = True

    key_to_val = {
        pygame.K_1: 1,
        pygame.K_2: 2,
        pygame.K_3: 3,
        pygame.K_4: 4,
        pygame.K_5: 5,
        pygame.K_6: 6,
        pygame.K_7: 7,
        pygame.K_8: 8,
        pygame.K_9: 9,
    }

    while run:
        screen.fill((255, 255, 255))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                if pos[1] < GRID_SIZE:
                    x = int(pos[0] // DIF)
                    y = int(pos[1] // DIF)
                    flag1 = 1

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    run = False

                elif event.key == pygame.K_LEFT:
                    x = max(0, x - 1)
                    flag1 = 1

                elif event.key == pygame.K_RIGHT:
                    x = min(8, x + 1)
                    flag1 = 1

                elif event.key == pygame.K_UP:
                    y = max(0, y - 1)
                    flag1 = 1

                elif event.key == pygame.K_DOWN:
                    y = min(8, y + 1)
                    flag1 = 1

                elif event.key in key_to_val:
                    val = key_to_val[event.key]

                elif event.key == pygame.K_RETURN:
                    flag2 = 1

                elif event.key == pygame.K_r:
                    rs = 0
                    error = 0
                    flag2 = 0
                    grid = empty_grid()

                elif event.key == pygame.K_d:
                    rs = 0
                    error = 0
                    flag2 = 0
                    grid = copy_grid(DEFAULT_GRID)

        if flag2 == 1:
            # GEÄNDERT: Solver-Aufruf ist asynchron.
            if not await solve(screen, grid, font1):
                error = 1
            else:
                rs = 1
            flag2 = 0

        if val != 0:
            if valid(grid, x, y, val):
                grid[x][y] = val
                flag1 = 0
            else:
                raise_error2(screen, font1)
            val = 0

        if error == 1:
            raise_error1(screen, font1)

        if rs == 1:
            result(screen, font1)

        draw_board(screen, grid, font1)

        if flag1 == 1:
            draw_box(screen, x, y)

        instruction(screen, font2)

        pygame.display.update()
        clock.tick(60)

        # NEU: Gibt dem Browser regelmäßig die Kontrolle zurück.
        await asyncio.sleep(0)


# GEÄNDERT: Programmstart mit asyncio.
if __name__ == "__main__":
    asyncio.run(play_sudoku_board())
