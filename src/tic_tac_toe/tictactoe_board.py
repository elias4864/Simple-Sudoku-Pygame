import pygame

WIDTH, HEIGHT = 300, 300
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LINE_WIDTH = 5


def draw_grid(screen):
    screen.fill(WHITE)
    for i in range(1, 3):
        pygame.draw.line(screen, BLACK, (0, i * HEIGHT // 3), (WIDTH, i * HEIGHT // 3), LINE_WIDTH)
        pygame.draw.line(screen, BLACK, (i * WIDTH // 3, 0), (i * WIDTH // 3, HEIGHT), LINE_WIDTH)


def draw_marks(screen, board, font):
    for row in range(3):
        for col in range(3):
            if board[row][col]:
                text = font.render(board[row][col], True, BLACK)
                x = col * WIDTH // 3 + WIDTH // 6 - text.get_width() // 2
                y = row * HEIGHT // 3 + HEIGHT // 6 - text.get_height() // 2
                screen.blit(text, (x, y))


def check_winner(board):
    for row in board:
        if row[0] == row[1] == row[2] != "":
            return row[0]
    for col in range(3):
        if board[0][col] == board[1][col] == board[2][col] != "":
            return board[0][col]
    if board[0][0] == board[1][1] == board[2][2] != "" or board[0][2] == board[1][1] == board[2][0] != "":
        return board[1][1]
    return None


def handle_click(pos, board, current_player):
    x, y = pos
    col = x // (WIDTH // 3)
    row = y // (HEIGHT // 3)
    if board[row][col] == "":
        board[row][col] = current_player
        return "O" if current_player == "X" else "X"
    return current_player


def play_board():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tic Tac Toe")
    font = pygame.font.Font(None, 100)
    clock = pygame.time.Clock()

    board = [["" for _ in range(3)] for _ in range(3)]
    current_player = "X"

    running = True
    while running:
        draw_grid(screen)
        draw_marks(screen, board, font)

        winner = check_winner(board)
        if winner:
            print(f"{winner} wins!")
            running = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and not winner:
                current_player = handle_click(event.pos, board, current_player)

        pygame.display.update()
        clock.tick(60)


if __name__ == "__main__":
    play_board()