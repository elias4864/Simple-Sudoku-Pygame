import random
import pygame

WIDTH = 600
HEIGHT = 400
CELL_SIZE = 20
FPS = 10

BLACK = (18, 18, 18)
WHITE = (255, 255, 255)
GREEN = (70, 200, 90)
RED = (230, 60, 70)


def create_food(snake):
    free_cells = [
        [x, y]
        for x in range(0, WIDTH, CELL_SIZE)
        for y in range(0, HEIGHT, CELL_SIZE)
        if [x, y] not in snake
    ]

    return random.choice(free_cells) if free_cells else None


def reset_game():
    snake = [
        [120, 100],
        [100, 100],
        [80, 100]
    ]

    direction = (CELL_SIZE, 0)
    food = create_food(snake)
    score = 0
    game_over = None

    return snake, direction, food, score, game_over


def play_snake():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake Game")

    clock = pygame.time.Clock()

    font = pygame.font.Font(None, 30)
    message_font = pygame.font.Font(None, 40)
    small_font = pygame.font.Font(None, 24)

    snake, direction, food, score, game_over = reset_game()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif game_over is not None and event.key == pygame.K_RETURN:
                    snake, direction, food, score, game_over = reset_game()

                elif game_over is None:
                    if event.key == pygame.K_UP and direction != (0, CELL_SIZE):
                        direction = (0, -CELL_SIZE)

                    elif event.key == pygame.K_DOWN and direction != (0, -CELL_SIZE):
                        direction = (0, CELL_SIZE)

                    elif event.key == pygame.K_LEFT and direction != (CELL_SIZE, 0):
                        direction = (-CELL_SIZE, 0)

                    elif event.key == pygame.K_RIGHT and direction != (-CELL_SIZE, 0):
                        direction = (CELL_SIZE, 0)

        if not running:
            break

        if game_over is None:
            new_head = [
                snake[0][0] + direction[0],
                snake[0][1] + direction[1]
            ]

            snake.insert(0, new_head)

            if food is not None and new_head == food:
                score += 1

                if score >= 10:
                    game_over = "won"
                else:
                    food = create_food(snake)

            else:
                snake.pop()

            if (
                new_head[0] < 0
                or new_head[0] >= WIDTH
                or new_head[1] < 0
                or new_head[1] >= HEIGHT
            ):
                game_over = "lost"

            elif new_head in snake[1:]:
                game_over = "lost"

        screen.fill(BLACK)

        for segment in snake:
            pygame.draw.rect(
                screen,
                GREEN,
                (segment[0], segment[1], CELL_SIZE, CELL_SIZE)
            )

        if food is not None:
            pygame.draw.rect(
                screen,
                RED,
                (food[0], food[1], CELL_SIZE, CELL_SIZE)
            )

        score_text = font.render(f"Score: {score}", True, WHITE)
        screen.blit(score_text, (10, 10))

        if game_over is not None:
            if game_over == "won":
                message = "You Win! Score: 10"
            else:
                message = "Game Over"

            message_text = message_font.render(message, True, WHITE)

            restart_text = small_font.render(
                "Press Enter to restart or Esc to quit",
                True,
                WHITE
            )

            screen.blit(
                message_text,
                message_text.get_rect(
                    center=(WIDTH // 2, HEIGHT // 2 - 20)
                )
            )

            screen.blit(
                restart_text,
                restart_text.get_rect(
                    center=(WIDTH // 2, HEIGHT // 2 + 20)
                )
            )

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    play_snake()