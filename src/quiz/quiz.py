import pygame

WIDTH = 720
HEIGHT = 720
WHITE = (255, 255, 255)
BG = (60, 25, 60)

QUESTIONS = (
    ("Which keyword defines a function in Python?", ["def"]),
    ("What file extension do Python source files use?", ["py", ".py"]),
    ("Which function prints text in the terminal?", ["print", "print()"]),
)


def draw_text(screen, text, font, color, x, y):
    rendered = font.render(text, True, color)
    screen.blit(rendered, (x, y))


def game():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Quiz")

    font = pygame.font.SysFont("Corbel", 40)
    small_font = pygame.font.SysFont("Corbel", 30)
    clock = pygame.time.Clock()

    score = 0
    question_number = 0
    user_answer = ""
    finished = False
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif not finished:
                    if event.key == pygame.K_RETURN:
                        response = user_answer.strip().lower()
                        if response in QUESTIONS[question_number][1]:
                            score += 1

                        question_number += 1
                        user_answer = ""

                        if question_number >= len(QUESTIONS):
                            finished = True

                    elif event.key == pygame.K_BACKSPACE:
                        user_answer = user_answer[:-1]

                    elif event.unicode and event.unicode.isprintable():
                        user_answer += event.unicode

        if not running:
            break

        screen.fill(BG)

        if not finished:
            draw_text(
                screen,
                f"Question {question_number + 1}/{len(QUESTIONS)}",
                font,
                WHITE,
                40,
                80,
            )
            draw_text(
                screen,
                QUESTIONS[question_number][0],
                small_font,
                WHITE,
                40,
                220,
            )
            draw_text(screen, user_answer, font, WHITE, 40, 350)
            draw_text(screen, "Press ENTER to submit", small_font, WHITE, 40, 500)
        else:
            draw_text(screen, "Quiz Finished!", font, WHITE, 200, 250)
            draw_text(
                screen,
                f"Score: {score}/{len(QUESTIONS)}",
                font,
                WHITE,
                200,
                350,
            )

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    game()