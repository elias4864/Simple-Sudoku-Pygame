from pathlib import Path
import pygame

WIDTH = 720
HEIGHT = 720
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BG = (60, 25, 60)

QUESTIONS = (
    ("Which keyword defines a function in Python?", ["def"]),
    ("What file extension do Python source files use?", ["py", ".py"]),
    ("Which function prints text in the terminal?", ["print", "print()"]),
)

BASE_DIR = Path(__file__).resolve().parents[2]
ASSET_DIR = BASE_DIR / "assets"
IMAGE_PATH = ASSET_DIR / "images" / "Thanks.jpg"
WIN_IMAGE_PATH = ASSET_DIR / "images" / "Win.jpg"
LOST_IMAGE_PATH = ASSET_DIR / "images" / "Lost.jpg"
DRAW_IMAGE_PATH = ASSET_DIR / "images" / "Draw.gif"


def find_win_sound() -> Path:
    direct = Path(__file__).resolve().parent / "emand_edroff-victory-bell-success-fanfare-576275.mp3"
    if direct.exists():
        return direct

    matches = list(BASE_DIR.rglob("*victory-bell*.mp3")) + list(BASE_DIR.rglob("*win*.mp3"))
    return matches[0] if matches else direct


def find_gameover_sound() -> Path:
    direct = Path(__file__).resolve().parent / "koiroylers-game-over-voice-355993.mp3"
    if direct.exists():
        return direct

    matches = list(BASE_DIR.rglob("*game-over*.mp3")) + list(BASE_DIR.rglob("*gameover*.mp3"))
    return matches[0] if matches else direct


def find_draw_sound() -> Path:
    direct = BASE_DIR / "drawn-sound.mp3"
    if direct.exists():
        return direct

    patterns = (
        "freesound_community-draw-sword1-44724.mp3",
        "*draw-sword*.mp3",
        "*draw*.mp3",
        "*sword*.mp3",
    )
    for pattern in patterns:
        match = next(BASE_DIR.rglob(pattern), None)
        if match is not None:
            return match

    return direct


WIN_SOUND_PATH = find_win_sound()
GAMEOVER_SOUND_PATH = find_gameover_sound()
DRAW_SOUND_PATH = find_draw_sound()


def _ensure_mixer() -> bool:
    if pygame.mixer.get_init() is not None:
        return True
    try:
        pygame.mixer.init()
        return True
    except pygame.error as err:
        print(f"Fehler beim Initialisieren des Mixers: {err}")
        return False


def load_image_safely(path: Path, scale_size=None, convert_alpha: bool = True):
    if not path.exists():
        print(f"Hinweis: Datei existiert nicht unter {path}")
        return None

    try:
        image = pygame.image.load(str(path))
        image = image.convert_alpha() if convert_alpha else image.convert()
        if scale_size is not None:
            image = pygame.transform.scale(image, scale_size)
        print(f"Erfolg: Bild geladen ({image.get_width()}x{image.get_height()} px)")
        return image
    except pygame.error as err:
        print(f"Fehler beim Laden von {path}: {err}")
        return None


def _load_draw_frames():
    if not DRAW_IMAGE_PATH.exists():
        print(f"Hinweis: Datei existiert nicht unter {DRAW_IMAGE_PATH}")
        return None
    if DRAW_IMAGE_PATH.suffix.lower() == ".gif":
        try:
            from PIL import Image, ImageSequence

            frames = []
            with Image.open(DRAW_IMAGE_PATH) as pil_img:
                for frame in ImageSequence.Iterator(pil_img):
                    duration = max(20, int(frame.info.get("duration", 80)))
                    rgba = frame.convert("RGBA")
                    surf = pygame.image.frombuffer(rgba.tobytes(), rgba.size, "RGBA").copy()
                    scaled = pygame.transform.smoothscale(surf, (WIDTH, HEIGHT))
                    frames.append((scaled, duration))
            if frames:
                print(f"Erfolg: GIF geladen ({len(frames)} Frames)")
                return frames
        except Exception as err:
            print(f"Fehler beim Laden des GIFs {DRAW_IMAGE_PATH}: {err}")

    img = load_image_safely(DRAW_IMAGE_PATH, scale_size=(WIDTH, HEIGHT), convert_alpha=True)
    return [(img, 100)] if img is not None else None


def _load_win_image():
    return load_image_safely(WIN_IMAGE_PATH, scale_size=(WIDTH, HEIGHT), convert_alpha=False)


def _load_lost_image():
    return load_image_safely(LOST_IMAGE_PATH, scale_size=(WIDTH, HEIGHT), convert_alpha=False)


def _load_sound_safely(path: Path):
    if not path.exists():
        print(f"Hinweis: Sounddatei nicht gefunden unter {path}")
        return None
    if not _ensure_mixer():
        return None
    try:
        sound = pygame.mixer.Sound(str(path))
        print(f"Erfolg: Sound geladen ({path.name})")
        return sound
    except pygame.error as err:
        print(f"Fehler beim Laden von {path}: {err}")
        return None


def _load_win_sound():
    return _load_sound_safely(WIN_SOUND_PATH)


def _load_gameover_sound():
    return _load_sound_safely(GAMEOVER_SOUND_PATH)


def _load_draw_sound():
    return _load_sound_safely(DRAW_SOUND_PATH)


def draw_text(screen, text, font, color, x, y):
    rendered = font.render(text, True, color)
    screen.blit(rendered, (x, y))


def draw_end_banner(screen, title_text: str, score_text: str, font, small_font):
    """Zeichnet einen halbtransparenten dunklen Balken, damit Text immer klar lesbar ist."""
    overlay = pygame.Surface((WIDTH, 180), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 185))
    screen.blit(overlay, (0, 225))
    draw_text(screen, title_text, font, WHITE, 180, 245)
    draw_text(screen, score_text, small_font, WHITE, 180, 315)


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
    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.init()
    _ensure_mixer()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Quiz")
    print("Welcome to the Questionquiz")

    thanks_img = load_image_safely(IMAGE_PATH)
    win_img = _load_win_image()
    lost_img = _load_lost_image()
    draw_frames = _load_draw_frames()

    win_sound = _load_win_sound()
    gameover_sound = _load_gameover_sound()
    draw_sound = _load_draw_sound()

    font = pygame.font.SysFont("Corbel", 40)
    small_font = pygame.font.SysFont("Corbel", 30)
    clock = pygame.time.Clock()

    score = 0
    question_number = 0
    user_answer = ""
    results = []
    finished = False
    end_sound_played = False
    running = True
    draw_frame_idx = 0
    draw_frame_timer = 0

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

        won = score == len(QUESTIONS)
        is_draw = (not won) and (score == 2)

        if finished and not end_sound_played:
            if won and win_sound is not None:
                win_sound.play()
            elif is_draw and draw_sound is not None:
                draw_sound.play()
            elif not won and gameover_sound is not None:
                gameover_sound.play()
            end_sound_played = True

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
            if won:
                if win_img is not None:
                    screen.blit(win_img, (0, 0))
                draw_end_banner(
                    screen,
                    "You Win!",
                    f"Score: {score}/{len(QUESTIONS)}",
                    font,
                    small_font,
                )
            elif is_draw:
                if draw_frames:
                    draw_frame_timer += clock.get_time()
                    current_surf, dur = draw_frames[draw_frame_idx]
                    if draw_frame_timer >= dur:
                        draw_frame_timer = 0
                        draw_frame_idx = (draw_frame_idx + 1) % len(draw_frames)
                        current_surf, _ = draw_frames[draw_frame_idx]
                    screen.blit(current_surf, (0, 0))
                draw_end_banner(
                    screen,
                    "Draw!",
                    f"Score: {score}/{len(QUESTIONS)}",
                    font,
                    small_font,
                )
            else:
                if lost_img is not None:
                    screen.blit(lost_img, (0, 0))
                draw_end_banner(
                    screen,
                    "Game Over!",
                    f"Score: {score}/{len(QUESTIONS)}",
                    font,
                    small_font,
                )

        pygame.display.flip()
        clock.tick(60)

    pygame.mixer.stop()
    show_thanks_screen(screen, clock, thanks_img)
    pygame.quit()

    print("\n--- Quiz Results ---")
    print(f"Final Score: {score}/{len(QUESTIONS)}")
    for idx, (q, ans, correct) in enumerate(results, start=1):
        status = "Correct" if correct else "Wrong"
        print(f"{idx}. {q} -> Your answer: '{ans}' [{status}]")
    print("Thank you for playing our Quiz")


if __name__ == "__main__":
    game()