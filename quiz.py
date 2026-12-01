
import pygame
import sys

pygame.init()

screen = pygame.display.set_mode((720, 720))
pygame.display.set_caption("Quiz")
pygame.display.set_icon(pygame.image.load("Quiz.jpg"))

WHITE = (255, 255, 255)
BG = (60, 25, 60)
started = False

font = pygame.font.SysFont("Corbel", 40)
small_font = pygame.font.SysFont("Corbel", 30)

questions = (
    ("Which keyword defines a function in Python?", ["def"]),
    ("What file extension do Python source files use?", ["py", ".py"]),
    ("Which function prints text in the terminal?", ["print", "print()"]),
)

score = 0
question_number = 0
user_answer = ""
finished = False


def draw_text(text, font, color, x, y):
    rendered = font.render(text, True, color)
    screen.blit(rendered, (x, y))


def game():
    global score, question_number, user_answer, finished

    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:

                if not finished:

                    if event.key == pygame.K_p:
                        started = True

                        response = user_answer.strip().lower()

                        if response in questions[question_number][1]:
                            score += 1

                        question_number += 1
                        user_answer = ""

                        if question_number >= len(questions):
                            finished = True

                    elif event.key == pygame.K_BACKSPACE:
                        user_answer = user_answer[:-1]

                    else:
                        user_answer += event.unicode

        screen.fill(BG)

        if not finished:

            draw_text(
                f"Question {question_number + 1}/{len(questions)}",
                font, WHITE, 40, 80
            )

            draw_text(
                questions[question_number][0],
                small_font, WHITE, 40, 220
            )

            draw_text(
                user_answer,
                font, WHITE, 40, 350
            )

            draw_text(
                "Press ENTER to submit",
                small_font, WHITE, 40, 500
            )

        else:

            draw_text("Quiz Finished!", font, WHITE, 200, 250)

            draw_text(
                f"Score: {score}/{len(questions)}",
                font, WHITE, 200, 350
            )

        pygame.display.update()
        clock.tick(60)


game()
