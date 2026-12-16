import pygame
import sys
# Initialize Pygame
pygame.init()
# Screen setup
WIDTH, HEIGHT = 300, 300
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tic Tac Toe")
# Colors and grid setup
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LINE_WIDTH = 5
board = [["" for _ in range(3)] for _ in range(3)]
current_player = "X"
def draw_grid():
   screen.fill(WHITE)
   for i in range(1, 3):
       pygame.draw.line(screen, BLACK, (0, i * HEIGHT // 3), (WIDTH, i * HEIGHT // 3), LINE_WIDTH)
       pygame.draw.line(screen, BLACK, (i * WIDTH // 3, 0), (i * WIDTH // 3, HEIGHT), LINE_WIDTH)
def draw_marks():
   font = pygame.font.Font(None, 100)
   for row in range(3):
       for col in range(3):
           if board[row][col]:
               text = font.render(board[row][col], True, BLACK)
               x = col * WIDTH // 3 + WIDTH // 6 - text.get_width() // 2
               y = row * HEIGHT // 3 + HEIGHT // 6 - text.get_height() // 2
               screen.blit(text, (x, y))
def check_winner():
   for row in board:
       if row[0] == row[1] == row[2] != "":
           return row[0]
   for col in range(3):
       if board[0][col] == board[1][col] == board[2][col] != "":
           return board[0][col]
   if board[0][0] == board[1][1] == board[2][2] != "" or board[0][2] == board[1][1] == board[2][0] != "":
       return board[1][1]
   return None
def handle_click(pos):
   global current_player
   x, y = pos
   col = x // (WIDTH // 3)
   row = y // (HEIGHT // 3)
   if board[row][col] == "":
       board[row][col] = current_player
       current_player = "O" if current_player == "X" else "X"
# Main loop
running = True
while running:
   draw_grid()
   draw_marks()
   winner = check_winner()
   if winner:
       print(f"{winner} wins!")
       running = False
   for event in pygame.event.get():
       if event.type == pygame.QUIT:
           running = False
       elif event.type == pygame.MOUSEBUTTONDOWN:
           handle_click(event.pos)
   pygame.display.update()
pygame.quit()
sys.exit()