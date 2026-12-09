from pathlib import Path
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

# Falls Thanks.jpg im Projektordner C:\Users\elias\Sudoku liegt:
BASE_DIR = Path(__file__).resolve().parents[2]
IMAGE_PATH = BASE_DIR / "Thanks.jpg"


def load_image_safely(path: Path):
    if not path.exists():
        print(f"Fehler: Datei existiert nicht unter {path}")
        return None

    try:
        image = pygame.image.load(str(path)).convert_alpha()
        print(f"Erfolg: Bild geladen ({image.get_width()}x{image.get_height()} px)")
        return image
    except pygame.error as err:
        print(f"Fehler beim Laden von {path}: {err}")
        return None


def draw_text(screen, text, font, color, x, y):
    rendered = font.render(text, True, color)
    screen.blit(rendered, (x, y))


def show_thanks_screen(screen, clock, thanks_img):
    """Zeigt das Thanks-Bild kurz an, bis eine Taste gedrückt, geklickt oder 3 Sek. gewartet wird."""
    if thanks_img is None:
        return

    scaled_img = pygame.transform.scale(thanks_img, (520, 400))
    rect = scaled_img.get_rect(center=(WIDTH // 2, HEIGHT // 2))

    start_ticks = pygame.time.get_ticks()
    waiting = True

    while waiting:
        for event in pygame.event.get():
            if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                waiting = False

        # Nach 3 Sekunden automatisch weiter
        if pygame.time.get_ticks() - start_ticks >= 3000:
            waiting = False

        screen.fill(WHITE)
        screen.blit(scaled_img, rect)
        pygame.display.flip()
        clock.tick(60)


def game():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Quiz")
    print("Welcome to the Questionquiz")

    thanks_img = load_image_safely(IMAGE_PATH)

    font = pygame.font.SysFont("Corbel", 40)
    small_font = pygame.font.SysFont("Corbel", 30)
    clock = pygame.time.Clock()

    score = 0
    question_number = 0
    user_answer = ""
    results = []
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
                        question_text, valid_answers = QUESTIONS[question_number]
                        cleaned_answer = user_answer.strip()
                        is_correct = cleaned_answer.lower() in valid_answers

                        if is_correct:
                            score += 1

                        results.append((question_text, cleaned_answer, is_correct))

                        question_number += 1
                        user_answer = ""

                        if question_number >= len(QUESTIONS):
                            finished = True

                    elif event.key == pygame.K_BACKSPACE:
                        user_answer = user_answer[:-1]

                    elif event.unicode and event.unicode.isprintable():
                        user_answer += event.unicode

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

    # Thanks-Bild vor pygame.quit() anzeigen
    show_thanks_screen(screen, clock, thanks_img)
    pygame.quit()

    # Ausgabe nach dem Exiten im Terminal
    print("\n--- Quiz Results ---")
    print(f"Final Score: {score}/{len(QUESTIONS)}")
    for idx, (q, ans, correct) in enumerate(results, start=1):
        status = "Correct" if correct else "Wrong"
        print(f"{idx}. {q} -> Your answer: '{ans}' [{status}]")
    print("Thank you for playing our Quiz")


if __name__ == "__main__":
    game()