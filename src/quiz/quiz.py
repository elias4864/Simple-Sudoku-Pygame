from pathlib import Path
import random
import pygame

WIDTH = 720
HEIGHT = 720
WHITE = (255, 255, 255)
GRAY = (190, 190, 190)
BG = (0, 0,255)

QUESTIONS_PER_ROUND = 5

TOPICS = {
    "Python Basics": [
        ("Which keyword defines a function in Python?", ["def"]),
        ("What file extension do Python source files use?", ["py", ".py"]),
        ("Which function prints text in the terminal?", ["print", "print()"]),
        ("Which built-in function returns the length of a list?", ["len", "len()"]),
        ("Which keyword starts a conditional branch in Python?", ["if"]),
        ("Which data type is immutable and uses parentheses ()?", ["tuple"]),
        ("Which keyword is used to handle exceptions?", ["try"]),
    ],
    "Web & HTTP": [
        ("Which HTTP status code stands for 'Not Found'?", ["404"]),
        ("Which tag defines a hyperlink in HTML?", ["a", "<a>"]),
        ("Which CSS property controls text color?", ["color"]),
        ("Which HTTP method is typically used to submit form data?", ["post"]),
        ("Which status code indicates a successful request (OK)?", ["200"]),
        ("What does DOM stand for in web development?", ["document object model"]),
    ],
    "Git & Linux": [
        ("Which Git command records changes to the repository?", ["git commit", "commit"]),
        ("Which Git command creates a new branch or switches to one?", ["git checkout", "git switch", "switch", "checkout"]),
        ("Which Linux command lists directory contents?", ["ls"]),
        ("Which Linux command changes the current directory?", ["cd"]),
        ("Which Git command sends local commits to a remote repo?", ["git push", "push"]),
        ("Which command shows the current working directory in Linux?", ["pwd"]),
    ],
}

ALL_QUESTIONS = [q for topic_questions in TOPICS.values() for q in topic_questions]

BASE_DIR = Path(__file__).resolve().parents[2]
IMAGE_PATH = BASE_DIR / "assets" / "images" / "Thanks.jpg"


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


def draw_wrapped_text(screen, text, font, color, x, y, max_width, line_spacing=8):
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        test_line = f"{current_line} {word}".strip()
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    line_height = font.get_linesize() + line_spacing
    for idx, line in enumerate(lines):
        draw_text(screen, line, font, color, x, y + idx * line_height)


def select_questions(choice_key: int):
    topic_names = list(TOPICS.keys())
    if choice_key == 0:
        pool = ALL_QUESTIONS
        label = "All Topics"
    elif 1 <= choice_key <= len(topic_names):
        label = topic_names[choice_key - 1]
        pool = TOPICS[label]
    else:
        return None, None

    count = min(QUESTIONS_PER_ROUND, len(pool))
    return label, random.sample(pool, count)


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

    topic_names = list(TOPICS.keys())
    selected_topic = None
    round_questions = []

    score = 0
    question_number = 0
    user_answer = ""
    results = []
    state = "topic_select"  # "topic_select" | "playing" | "finished"
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif state == "topic_select":
                    chosen_number = None
                    if event.key in (pygame.K_0, pygame.K_KP0):
                        chosen_number = 0
                    elif event.key in (pygame.K_1, pygame.K_KP1):
                        chosen_number = 1
                    elif event.key in (pygame.K_2, pygame.K_KP2):
                        chosen_number = 2
                    elif event.key in (pygame.K_3, pygame.K_KP3):
                        chosen_number = 3

                    if chosen_number is not None:
                        label, picked = select_questions(chosen_number)
                        if picked:
                            selected_topic = label
                            round_questions = picked
                            score = 0
                            question_number = 0
                            user_answer = ""
                            results = []
                            state = "playing"

                elif state == "playing":
                    if event.key == pygame.K_RETURN:
                        question_text, valid_answers = round_questions[question_number]
                        cleaned_answer = user_answer.strip()
                        is_correct = cleaned_answer.lower() in [
                            ans.lower() for ans in valid_answers
                        ]

                        if is_correct:
                            score += 1

                        results.append((question_text, cleaned_answer, is_correct))

                        question_number += 1
                        user_answer = ""

                        if question_number >= len(round_questions):
                            state = "finished"

                    elif event.key == pygame.K_BACKSPACE:
                        user_answer = user_answer[:-1]

                    elif event.unicode and event.unicode.isprintable():
                        user_answer += event.unicode

        screen.fill(BG)

        if state == "topic_select":
            draw_text(screen, "Choose a Topic", font, WHITE, 40, 70)
            for idx, name in enumerate(topic_names, start=1):
                draw_text(
                    screen,
                    f"[{idx}] {name} ({len(TOPICS[name])} questions)",
                    small_font,
                    WHITE,
                    40,
                    160 + idx * 55,
                )
            draw_text(
                screen,
                f"[0] Mixed / All Topics ({len(ALL_QUESTIONS)} questions)",
                small_font,
                GRAY,
                40,
                160 + (len(topic_names) + 1) * 55,
            )
            draw_text(
                screen,
                "Press a number key (0-3) to start",
                small_font,
                WHITE,
                40,
                540,
            )

        elif state == "playing":
            draw_text(
                screen,
                f"{selected_topic}  |  Question {question_number + 1}/{len(round_questions)}",
                small_font,
                GRAY,
                40,
                55,
            )
            draw_wrapped_text(
                screen,
                round_questions[question_number][0],
                font,
                WHITE,
                40,
                140,
                WIDTH - 80,
            )
            draw_text(screen, f"> {user_answer}", font, WHITE, 40, 350)
            draw_text(screen, "Press ENTER to submit", small_font, WHITE, 40, 520)

        else:
            draw_text(screen, "Quiz Finished!", font, WHITE, 200, 220)
            draw_text(
                screen,
                f"Topic: {selected_topic}",
                small_font,
                GRAY,
                200,
                285,
            )
            draw_text(
                screen,
                f"Score: {score}/{len(round_questions)}",
                font,
                WHITE,
                200,
                340,
            )

        pygame.display.flip()
        clock.tick(60)

    show_thanks_screen(screen, clock, thanks_img)
    pygame.quit()

    print("\n--- Quiz Results ---")
    print(f"Topic: {selected_topic}")
    print(f"Final Score: {score}/{len(round_questions)}")
    for idx, (q, ans, correct) in enumerate(results, start=1):
        status = "Correct" if correct else "Wrong"
        print(f"{idx}. {q} -> Your answer: '{ans}' [{status}]")
    print("Thank you for playing our Quiz")


if __name__ == "__main__":
    game()