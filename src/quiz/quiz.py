import random
import re
from pathlib import Path

import pygame

WIDTH = 720
HEIGHT = 720
WHITE = (255, 255, 255)
GRAY = (210, 215, 225)
GOLD = (255, 215, 90)
BG_MENU = (18, 34, 78)
BG_PLAYING = (22, 48, 96)
BG_WIN = (18, 82, 52)
BG_DRAW = (88, 66, 18)
BG_LOST = (86, 22, 34)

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
        ("Which keyword is used to define a class in Python?", ["class"]),
        ("Which built-in function converts a string or float to an integer?", ["int", "int()"]),
    ],
    "Web & HTTP": [
        ("Which HTTP status code stands for 'Not Found'?", ["404"]),
        ("Which tag defines a hyperlink in HTML?", ["a", "<a>"]),
        ("Which CSS property controls text color?", ["color"]),
        ("Which HTTP method is typically used to submit form data?", ["post"]),
        ("Which status code indicates a successful request (OK)?", ["200"]),
        ("What does DOM stand for in web development?", ["document object model"]),
        ("Which HTTP status code means 'Forbidden' or 'Unauthorized' (give one)?", ["403", "401"]),
        ("Which HTML tag is used for the largest heading?", ["h1", "<h1>"]),
    ],
    "Git & Linux": [
        ("Which Git command records changes to the repository?", ["git commit", "commit"]),
        ("Which Git command creates a new branch or switches to one?", ["git checkout", "git switch", "switch", "checkout"]),
        ("Which Linux command lists directory contents?", ["ls"]),
        ("Which Linux command changes the current directory?", ["cd"]),
        ("Which Git command sends local commits to a remote repo?", ["git push", "push"]),
        ("Which command shows the current working directory in Linux?", ["pwd"]),
        ("Which Git command downloads updates from a remote repo without merging?", ["git fetch", "fetch"]),
        ("Which Linux command changes file permissions?", ["chmod"]),
    ],
    "Databases & SQL": [
        ("Which SQL keyword is used to retrieve data from a table?", ["select"]),
        ("Which SQL clause filters rows based on a condition?", ["where"]),
        ("Which SQL operation combines rows from two or more tables?", ["join"]),
        ("Which constraint uniquely identifies each row in a table?", ["primary key"]),
        ("Which SQL statement removes existing rows from a table?", ["delete"]),
        ("Which SQL clause groups rows that have the same values?", ["group by"]),
    ],
    "Networking & Security": [
        ("Which protocol or service translates domain names to IP addresses?", ["dns"]),
        ("Which secure web protocol encrypts HTTP traffic over TLS?", ["https"]),
        ("Which default TCP port is used by HTTPS?", ["443"]),
        ("Which address identifies a device on a network (abbreviation)?", ["ip", "ip address"]),
        ("What does 2FA stand for in security?", ["two-factor authentication", "two factor authentication"]),
        ("Which network device forwards packets between different networks?", ["router"]),
    ],
    "Data Structures & Algorithms": [
        ("Which acronym describes stack ordering (Last-In, First-Out)?", ["lifo"]),
        ("Which acronym describes queue ordering (First-In, First-Out)?", ["fifo"]),
        ("What is the average search time complexity of a balanced binary search tree?", ["o(log n)", "log n"]),
        ("How are entries stored in a Python dictionary (two words)?", ["key-value", "key value"]),
        ("What is the average time complexity of Merge Sort or Quick Sort?", ["o(n log n)", "n log n"]),
    ],
}

ALL_QUESTIONS = [q for topic_questions in TOPICS.values() for q in topic_questions]

MODULE_DIR = Path(__file__).resolve().parent
BASE_DIR = MODULE_DIR.parents[1] if len(MODULE_DIR.parents) >= 2 else MODULE_DIR
ASSET_DIR = BASE_DIR / "assets"
IMAGES_DIR = ASSET_DIR / "images"
SOUNDS_DIR = ASSET_DIR / "sounds"
IMAGE_PATH = IMAGES_DIR / "Thanks.jpg"


def _find_asset(filename: str, patterns: tuple[str, ...]) -> Path:
    search_roots = [
        IMAGES_DIR,
        SOUNDS_DIR,
        ASSET_DIR,
        MODULE_DIR,
        MODULE_DIR / "assets",
        MODULE_DIR / "sounds",
        MODULE_DIR / "images",
        BASE_DIR,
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
    return IMAGES_DIR / filename


WIN_IMAGE_PATH = _find_asset("Win.jpg", ("*win*.jpg", "*win*.jpeg", "*win*.png"))
LOST_IMAGE_PATH = _find_asset(
    "Lost.jpg",
    ("*lost*.jpg", "*lost*.jpeg", "*lost*.png", "*gameover*.jpg", "*gameover*.png"),
)
THANKS_IMAGE_PATH = _find_asset(
    "Thanking.gif",
    ("*thanking*.gif", "*thanking*.jpg", "*thanking*.png"),
)
DRAW_IMAGE_PATH = _find_asset(
    "Draw.gif",
    ("*draw*.gif", "*draw*.jpg", "*draw*.png", "*tie*.gif", "*tie*.jpg", "*tie*.png"),
)
WELCOME_PATH = _find_asset(
    "Welcome.gif",
    ("*welcome*.gif", "*welcome*.jpg", "*welcome*.jpeg", "*welcome*.png", "*start*.gif", "*start*.png"),
)
PLAYING_IMAGE_PATH = _find_asset(
    "Playing.webp",
    ("*playing*.webp", "*playing*.png", "*playing*.jpg", "*playing*.jpeg"),
)


def find_quiz_sound() -> Path:
    return _find_asset(
        "vadim_makes_sound-quiz-thinking-timer-loop-551268.mp3",
        ("*quiz-thinking-timer-loop*.mp3", "*quiz*.mp3", "*timer-loop*.mp3"),
    )


def find_win_sound() -> Path:
    return _find_asset(
        "emand_edroff-victory-bell-success-fanfare-576275.mp3",
        ("*victory-bell*.mp3", "*victory*.mp3", "*win*.mp3", "*win*.wav"),
    )


def find_gameover_sound() -> Path:
    return _find_asset(
        "koiroylers-game-over-voice-355993.mp3",
        ("*game-over*.mp3", "*gameover*.mp3", "*game_over*.mp3", "*gameover*.wav"),
    )


def find_welcome_sound() -> Path:
    return _find_asset(
        "freesound_community-game-start-6104.mp3",
        (
            "*game-start*.mp3",
            "*game_start*.mp3",
            "*start*.mp3",
            "*welcome*.mp3",
            "*begin*.mp3",
            "*start*.wav",
            "*welcome*.wav",
        ),
    )


def find_draw_sound() -> Path:
    return _find_asset(
        "drawn-sound.mp3",
        (
            "drawn-sound.mp3",
            "freesound_community-draw-sword1-44724.mp3",
            "*draw-sword*.mp3",
            "*draw*.mp3",
            "*tie*.mp3",
            "*sword*.mp3",
            "*draw*.wav",
        ),
    )


QUIZ_SOUND_PATH = find_quiz_sound()
WIN_SOUND_PATH = find_win_sound()
DRAW_SOUND_PATH = find_draw_sound()
GAMEOVER_SOUND_PATH = find_gameover_sound()
WELCOME_SOUND_PATH = find_welcome_sound()


def _ensure_mixer() -> bool:
    if pygame.mixer.get_init() is not None:
        return True
    try:
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.mixer.init()
        pygame.mixer.set_num_channels(16)
        return True
    except pygame.error as err:
        print(f"Fehler beim Initialisieren des Mixers: {err}")
        return False


def _load_via_pil(path: Path, scale_size=None, convert_alpha: bool = True):
    try:
        from PIL import Image

        mode = "RGBA" if convert_alpha else "RGB"
        with Image.open(path) as pil_img:
            converted = pil_img.convert(mode)
            surface = pygame.image.frombuffer(
                converted.tobytes(), converted.size, mode
            ).copy()
        surface = surface.convert_alpha() if convert_alpha else surface.convert()
        if scale_size is not None:
            surface = pygame.transform.scale(surface, scale_size)
        return surface
    except Exception as err:  # noqa: BLE001 - Pillow decoding is a best-effort fallback
        print(f"PIL-Fallback für {path} fehlgeschlagen: {err}")
        return None


def load_image_safely(path: Path | None, scale_size=None, convert_alpha: bool = True):
    if path is None or not path.exists():
        print(f"Hinweis: Bild nicht gefunden unter {path}")
        return None

    try:
        image = pygame.image.load(str(path))
        image = image.convert_alpha() if convert_alpha else image.convert()
        if scale_size is not None:
            image = pygame.transform.scale(image, scale_size)
        print(f"Erfolg: Bild geladen -> {path} ({image.get_width()}x{image.get_height()} px)")
        return image
    except pygame.error as err:
        if path.suffix.lower() == ".webp":
            pil_surf = _load_via_pil(path, scale_size=scale_size, convert_alpha=convert_alpha)
            if pil_surf is not None:
                print(f"Erfolg: WebP via PIL geladen -> {path}")
                return pil_surf
        print(f"Fehler beim Laden des Bildes {path}: {err}")
        return None


def _load_gif_frames(
    image_path: Path | None, width: int, height: int
) -> list[tuple[pygame.Surface, int]] | None:
    if image_path is None or not image_path.exists():
        print(f"Hinweis: GIF-Datei nicht gefunden unter {image_path}")
        return None
    if image_path.suffix.lower() == ".gif":
        try:
            from PIL import Image, ImageSequence

            frames: list[tuple[pygame.Surface, int]] = []
            with Image.open(image_path) as pil_img:
                for frame in ImageSequence.Iterator(pil_img):
                    duration = max(20, int(frame.info.get("duration", 80)))
                    rgba = frame.convert("RGBA")
                    surf = pygame.image.frombuffer(
                        rgba.tobytes(), rgba.size, "RGBA"
                    ).copy()
                    scaled = pygame.transform.smoothscale(surf, (width, height))
                    frames.append((scaled, duration))
            if frames:
                print(f"Erfolg: GIF geladen ({len(frames)} Frames) -> {image_path}")
                return frames
        except ImportError:
            print("Hinweis: Pillow (PIL) nicht installiert – nutze Bild-Fallback.")
        except Exception as err:  # noqa: BLE001 - GIF loading is a best-effort fallback
            print(f"Fehler beim Laden des GIFs {image_path}: {err}")

    img = load_image_safely(image_path, scale_size=(width, height), convert_alpha=True)
    return [(img, 100)] if img is not None else None


def _load_sound_safely(path: Path | None, label: str = ""):
    if path is None or not path.exists():
        print(f"Hinweis: Sound ({label}) nicht gefunden unter {path}")
        return None
    if not _ensure_mixer():
        return None
    try:
        sound = pygame.mixer.Sound(str(path))
        print(f"Erfolg: Sound ({label}) geladen -> {path}")
        return sound
    except pygame.error as err:
        print(f"Hinweis: Sound-Objekt für {path} fehlgeschlagen ({err}), nutze Path-Fallback.")
        return path


def _play_sound_safely(
    sound_or_path,
    label: str = "",
    volume: float = 1.0,
    loops: int = 0,
    channel: pygame.mixer.Channel | None = None,
):
    if sound_or_path is None or not _ensure_mixer():
        print(f"Hinweis: Kein Sound für {label or 'unbekannt'} verfügbar.")
        return None
    clamped_vol = max(0.0, min(1.0, volume))
    if isinstance(sound_or_path, pygame.mixer.Sound):
        sound_or_path.set_volume(clamped_vol)
        if channel is not None:
            channel.play(sound_or_path, loops=loops)
            print(f"Erfolg: Sound ({label}) auf Kanal abgespielt.")
            return channel
        played_channel = sound_or_path.play(loops=loops)
        print(f"Erfolg: Sound ({label}) abgespielt.")
        return played_channel
    if isinstance(sound_or_path, Path) and sound_or_path.exists():
        try:
            pygame.mixer.music.load(str(sound_or_path))
            pygame.mixer.music.set_volume(clamped_vol)
            pygame.mixer.music.play(loops=loops)
            print(f"Erfolg: Musik-Fallback ({label}) abgespielt -> {sound_or_path}")
        except pygame.error as err:
            print(f"Fehler beim Abspielen von {sound_or_path} ({label}): {err}")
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


def draw_end_banner(
    screen,
    title_text: str,
    subtitle_text: str,
    score_text: str,
    font,
    small_font,
    accent_color=GOLD,
):
    overlay = pygame.Surface((WIDTH, 210), pygame.SRCALPHA)
    overlay.fill((12, 18, 32, 200))
    screen.blit(overlay, (0, 215))
    draw_text(screen, title_text, font, accent_color, 140, 232)
    draw_text(screen, subtitle_text, small_font, GRAY, 140, 285)
    draw_text(screen, score_text, font, WHITE, 140, 335)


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


def _key_to_choice_number(key: int, max_topic_index: int) -> int | None:
    number_keys = {
        pygame.K_0: 0, pygame.K_KP0: 0,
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
    choice = number_keys.get(key)
    if choice is None:
        return None
    if 0 <= choice <= max_topic_index:
        return choice
    return None


def show_thanks_screen(screen, clock, thanks_img, gif_frames=None):
    """Zeigt das Thanks-Bild bzw. die Thanks-Animation am Ende zuverlässig an."""
    if thanks_img is None and not gif_frames:
        return

    scaled_img = (
        pygame.transform.scale(thanks_img, (520, 400))
        if thanks_img is not None
        else None
    )
    rect = (
        scaled_img.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        if scaled_img is not None
        else pygame.Rect(0, 0, WIDTH, HEIGHT)
    )

    frame_idx = 0
    frame_timer = 0
    start_ticks = pygame.time.get_ticks()
    waiting = True

    while waiting:
        dt = clock.tick(60)
        for event in pygame.event.get():
            if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                waiting = False

        if pygame.time.get_ticks() - start_ticks >= 3000:
            waiting = False

        screen.fill(BG_MENU)
        if gif_frames:
            frame_timer += dt
            current_surf, dur = gif_frames[frame_idx]
            if frame_timer >= dur:
                frame_timer = 0
                frame_idx = (frame_idx + 1) % len(gif_frames)
                current_surf, _ = gif_frames[frame_idx]
            screen.blit(current_surf, (0, 0))
        elif scaled_img is not None:
            screen.blit(scaled_img, rect)

        pygame.display.flip()


def normalize_answer(text: str) -> str:
    cleaned = text.strip().lower()
    cleaned = re.sub(r"^[.\s(]+|[.\s)]+$", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned


def game():
    pygame.init()
    _ensure_mixer()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Quiz")
    print("Welcome to the Official Quiz")

    thanks_target = IMAGE_PATH if IMAGE_PATH.exists() else THANKS_IMAGE_PATH
    thanks_img = load_image_safely(thanks_target)
    thanks_frames = (
        _load_gif_frames(thanks_target, WIDTH, HEIGHT)
        if thanks_target and thanks_target.suffix.lower() == ".gif"
        else None
    )
    playing_img = load_image_safely(PLAYING_IMAGE_PATH, scale_size=(WIDTH, HEIGHT), convert_alpha=True)
    win_img = load_image_safely(WIN_IMAGE_PATH, scale_size=(WIDTH, HEIGHT), convert_alpha=False)
    lost_img = load_image_safely(LOST_IMAGE_PATH, scale_size=(WIDTH, HEIGHT), convert_alpha=False)
    draw_frames = _load_gif_frames(DRAW_IMAGE_PATH, WIDTH, HEIGHT)

    quiz_sound = _load_sound_safely(QUIZ_SOUND_PATH, "QUIZ_LOOP")
    win_sound = _load_sound_safely(WIN_SOUND_PATH, "WIN")
    gameover_sound = _load_sound_safely(GAMEOVER_SOUND_PATH, "GAMEOVER")
    draw_sound = _load_sound_safely(DRAW_SOUND_PATH, "DRAW")
    welcome_sound = _load_sound_safely(WELCOME_SOUND_PATH, "WELCOME")

    playing_channel = pygame.mixer.Channel(1) if pygame.mixer.get_init() is not None else None
    _play_sound_safely(welcome_sound, "WELCOME to the Quiz", volume=0.9)

    font = pygame.font.SysFont("Corbel", 40)
    small_font = pygame.font.SysFont("Corbel", 28)
    clock = pygame.time.Clock()

    topic_names = list(TOPICS.keys())
    selected_topic = None
    round_questions = []

    score = 0
    question_number = 0
    user_answer = ""
    answered_count = 0
    results = []
    state = "topic_select"
    playing_sound_started = False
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

                elif state == "topic_select":
                    chosen_number = _key_to_choice_number(event.key, len(topic_names))
                    if chosen_number is not None:
                        label, picked = select_questions(chosen_number)
                        if picked:
                            selected_topic = label
                            round_questions = picked
                            score = 0
                            question_number = 0
                            answered_count = 0
                            user_answer = ""
                            results = []
                            playing_sound_started = False
                            end_sound_played = False
                            draw_frame_idx = 0
                            draw_frame_timer = 0
                            state = "playing"

                elif state == "playing":
                    if event.key == pygame.K_RETURN:
                        answered_count += 1
                        question_text, valid_answers = round_questions[question_number]
                        cleaned_answer = user_answer.strip()
                        norm_user = normalize_answer(cleaned_answer)
                        norm_valid = [normalize_answer(ans) for ans in valid_answers]
                        is_correct = norm_user in norm_valid

                        if is_correct:
                            score += 1
                        else:
                            score = score - 1

                        results.append((question_text, cleaned_answer, is_correct))

                        question_number += 1
                        user_answer = ""

                        if question_number >= len(round_questions):
                            state = "finished"

                    elif event.key == pygame.K_BACKSPACE:
                        user_answer = user_answer[:-1]

                    elif event.unicode and event.unicode.isprintable():
                        user_answer += event.unicode

        if state == "playing" and not playing_sound_started:
            pygame.mixer.music.stop()
            _play_sound_safely(
                quiz_sound,
                "Quiz Thinking Loop",
                volume=0.45,
                loops=-1,
                channel=playing_channel,
            )
            playing_sound_started = True

        total_questions = len(round_questions)
        pass_score = (total_questions + 1) // 2
        won = total_questions > 0 and score >= pass_score
        is_draw = total_questions > 0 and (not won) and (score == max(1, pass_score - 1))

        if state == "finished" and not end_sound_played:
            if playing_channel is not None:
                playing_channel.stop()
            pygame.mixer.stop()
            if won:
                _play_sound_safely(win_sound, "WIN", volume=1.0)
            elif is_draw:
                _play_sound_safely(draw_sound, "DRAW", volume=1.0)
            else:
                _play_sound_safely(gameover_sound, "GAMEOVER", volume=1.0)
            end_sound_played = True

        if state == "topic_select":
            screen.fill(BG_MENU)
        elif state == "playing":
            screen.fill(BG_PLAYING)
        elif won:
            screen.fill(BG_WIN)
        elif is_draw:
            screen.fill(BG_DRAW)
        else:
            screen.fill(BG_LOST)

        if state == "topic_select":
            draw_text(screen, "Choose a Topic", font, GOLD, 40, 45)
            row_spacing = 46
            start_y = 115
            for idx, name in enumerate(topic_names, start=1):
                draw_text(
                    screen,
                    f"[{idx}] {name} ({len(TOPICS[name])} questions)",
                    small_font,
                    WHITE,
                    40,
                    start_y + (idx - 1) * row_spacing,
                )
            draw_text(
                screen,
                f"[0] Mixed / All Topics ({len(ALL_QUESTIONS)} questions)",
                small_font,
                GOLD,
                40,
                start_y + len(topic_names) * row_spacing,
            )
            draw_text(
                screen,
                f"Press a number key (0-{len(topic_names)}) to start",
                small_font,
                GRAY,
                40,
                HEIGHT - 80,
            )

        elif state == "playing":
            if playing_img is not None and answered_count > 0:
                screen.blit(playing_img, (0, 0))
                backdrop = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                backdrop.fill((12, 24, 52, 135))
                screen.blit(backdrop, (0, 0))

            draw_text(
                screen,
                f"{selected_topic}  |  Question {question_number + 1}/{total_questions}",
                small_font,
                GOLD,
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
            draw_text(screen, "Press ENTER to submit", small_font, GRAY, 40, 520)

        else:
            if won:
                if win_img is not None:
                    screen.blit(win_img, (0, 0))
                draw_end_banner(
                    screen,
                    "You Win!",
                    f"Topic: {selected_topic}",
                    f"Score: {score}/{total_questions}",
                    font,
                    small_font,
                    accent_color=(120, 235, 165),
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
                    f"Topic: {selected_topic}",
                    f"Score: {score}/{total_questions}",
                    font,
                    small_font,
                    accent_color=GOLD,
                )
            else:
                if lost_img is not None:
                    screen.blit(lost_img, (0, 0))
                draw_end_banner(
                    screen,
                    "Game Over!",
                    f"Topic: {selected_topic}",
                    f"Score: {score}/{total_questions}",
                    font,
                    small_font,
                    accent_color=(245, 120, 130),
                )

        pygame.display.flip()
        clock.tick(120)

    if playing_channel is not None:
        playing_channel.stop()
    pygame.mixer.stop()
    pygame.mixer.music.stop()
    show_thanks_screen(screen, clock, thanks_img, gif_frames=thanks_frames)

    pygame.quit()

    print("\n--- Quiz Results ---")
    print(f"Topic: {selected_topic}")
    print(f"Final Score: {score}/{total_questions}")
    for idx, (q, ans, correct) in enumerate(results, start=1):
        status = "Correct" if correct else "Wrong"
        print(f"{idx}. {q} -> Your answer: '{ans}' [{status}]")
    print("Thank you for playing our Quiz")


if __name__ == "__main__":
    game()