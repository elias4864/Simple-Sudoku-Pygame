from pathlib import Path
import random
from PIL import Image, ImageSequence
import pygame

WIDTH = 600
HEIGHT = 400
CELL_SIZE = 20
BASE_FPS = 10
MAX_FPS = 18

BLACK = (18, 18, 18)
WHITE = (255, 255, 255)
GREEN = (70, 200, 90)
YELLOW = (240, 200, 60)
ORANGE = (255, 145, 40)
RED = (230, 60, 70)
BORDER_COLOR = (75, 75, 85)

POINTS_PER_SHRINK = 2          # Alle 2 Punkte schrumpft der Bereich
SHRINK_STEP = CELL_SIZE        # Um 1 Zelle pro Seite nach innen
MIN_PLAY_WIDTH = 160
MIN_PLAY_HEIGHT = 120
EDGE_PENALTY_COOLDOWN_MS = 1000

BASE_DIR = Path(__file__).resolve().parents[2]
GAMEOVER_SOUND_PATH = Path(__file__).resolve().parent / "universfield-game-over-deep-male-voice-clip-352695.mp3"
GIF_PATH = BASE_DIR / "Game Over.gif"
WIN_IMAGE_PATH = BASE_DIR / "Win2.gif"


def find_gameover_sound() -> Path:
    direct = Path(__file__).resolve().parent / "universfield-game-over-deep-male-voice-clip-352695.mp3"
    if direct.exists():
        return direct

    matches = list(BASE_DIR.rglob("*game-over*.mp3")) + list(BASE_DIR.rglob("*gameover*.mp3"))
    return matches[0] if matches else direct


GAMEOVER_SOUND_PATH = find_gameover_sound()


def load_win_image(path: Path, size: tuple[int, int] = (220, 140)):
    """Lädt das Gewinn-Bild als skaliertes Pygame-Surface."""
    if not path.exists():
        print(f"Hinweis: Keine Win-Bilddatei unter {path} gefunden.")
        return None
    try:
        img = pygame.image.load(str(path)).convert_alpha()
        print(f"Erfolg: Win-Bild geladen ({path.name})")
        return pygame.transform.smoothscale(img, size)
    except pygame.error as err:
        print(f"Fehler beim Laden des Win-Bildes {path}: {err}")
        return None


def load_gif_frames(path: Path, size: tuple[int, int] | None = None):
    """Lädt alle Frames eines GIFs als (Surface, dauer_in_ms)-Liste."""
    if not path.exists():
        print(f"Hinweis: Keine GIF-Datei unter {path} gefunden.")
        return []

    try:
        pil_img = Image.open(path)
        frames = []

        for frame in ImageSequence.Iterator(pil_img):
            rgba_frame = frame.convert("RGBA")
            if size is not None:
                rgba_frame = rgba_frame.resize(size, Image.Resampling.LANCZOS)

            mode = rgba_frame.mode
            frame_size = rgba_frame.size
            data = rgba_frame.tobytes()

            surface = pygame.image.fromstring(data, frame_size, mode).convert_alpha()
            duration_ms = frame.info.get("duration", 100)
            frames.append((surface, max(duration_ms, 20)))

        print(f"Erfolg: GIF geladen ({len(frames)} Frames)")
        return frames
    except Exception as err:
        print(f"Fehler beim Laden des GIFs {path}: {err}")
        return []


def get_shrink_steps(score: int) -> int:
    return max(0, score // POINTS_PER_SHRINK)


def get_play_bounds(score: int):
    """Gibt (left, top, right, bottom) des aktuellen aktiven Spielbereichs zurück."""
    steps = get_shrink_steps(score)
    max_shrink_x = max(0, (WIDTH - MIN_PLAY_WIDTH) // 2)
    max_shrink_y = max(0, (HEIGHT - MIN_PLAY_HEIGHT) // 2)

    shrink_x = min(steps * SHRINK_STEP, max_shrink_x)
    shrink_y = min(steps * SHRINK_STEP, max_shrink_y)

    left = (shrink_x // CELL_SIZE) * CELL_SIZE
    top = (shrink_y // CELL_SIZE) * CELL_SIZE
    right = max(left + CELL_SIZE, WIDTH - left)
    bottom = max(top + CELL_SIZE, HEIGHT - top)
    return left, top, right, bottom


def is_pos_near_edge(pos, bounds, margin_cells: int = 2) -> bool:
    """Prüft, ob eine Zelle innerhalb der letzten margin_cells zum aktuellen Rand liegt."""
    if pos is None:
        return False
    left, top, right, bottom = bounds
    margin = margin_cells * CELL_SIZE
    return (
        pos[0] < left + margin
        or pos[0] >= right - margin
        or pos[1] < top + margin
        or pos[1] >= bottom - margin
    )


def create_food(snake, bounds):
    left, top, right, bottom = bounds
    free_cells = [
        [x, y]
        for x in range(left, right, CELL_SIZE)
        for y in range(top, bottom, CELL_SIZE)
        if [x, y] not in snake
    ]
    return random.choice(free_cells) if free_cells else None


def ensure_food_in_bounds(food, snake, bounds):
    """Stellt sicher, dass das Futter immer auf einem gültigen freien Feld im Bereich liegt."""
    left, top, right, bottom = bounds
    if (
        food is None
        or food in snake
        or food[0] < left
        or food[0] >= right
        or food[1] < top
        or food[1] >= bottom
    ):
        return create_food(snake, bounds)
    return food


def reset_game():
    snake = [
        [200, 200],
        [180, 200],
        [160, 200],
    ]
    direction = (CELL_SIZE, 0)
    score = 0
    bounds = get_play_bounds(score)
    food = create_food(snake, bounds)
    game_over = None
    return snake, direction, food, score, game_over


def play_snake():
    pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
    pygame.init()
    if not pygame.mixer.get_init():
        pygame.mixer.init()

    gameover_sound = None
    use_music_fallback = False

    if GAMEOVER_SOUND_PATH.exists():
        try:
            gameover_sound = pygame.mixer.Sound(str(GAMEOVER_SOUND_PATH))
            gameover_sound.set_volume(1.0)
            print(f"Erfolg: Sound geladen ({GAMEOVER_SOUND_PATH.name})")
        except pygame.error as err:
            print(f"Warnung: Sound-Objekt fehlgeschlagen ({err}), nutze mixer.music...")
            try:
                pygame.mixer.music.load(str(GAMEOVER_SOUND_PATH))
                pygame.mixer.music.set_volume(1.0)
                use_music_fallback = True
                print(f"Erfolg: Music-Stream geladen ({GAMEOVER_SOUND_PATH.name})")
            except pygame.error as music_err:
                print(f"Fehler: Auch mixer.music konnte Datei nicht laden: {music_err}")
    else:
        print(f"Hinweis: Keine Sounddatei unter {GAMEOVER_SOUND_PATH} gefunden.")

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake Game")
    print("Welcome to the Snake Game!")

    win_image = load_win_image(WIN_IMAGE_PATH, size=(220, 140))
    gif_frames = load_gif_frames(GIF_PATH, size=(120, 120))
    gif_index = 0
    gif_timer_ms = 0

    clock = pygame.time.Clock()

    font = pygame.font.Font(None, 30)
    message_font = pygame.font.Font(None, 40)
    small_font = pygame.font.Font(None, 24)

    snake, direction, food, score, game_over = reset_game()
    gameover_sound_played = False
    penalty_timer_ms = 0
    blink_timer_ms = 0
    near_edge = False
    running = True

    while running:
        steps = get_shrink_steps(score)
        current_fps = min(MAX_FPS, BASE_FPS + steps)
        dt_ms = clock.tick(current_fps)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif game_over is not None and event.key == pygame.K_RETURN:
                    snake, direction, food, score, game_over = reset_game()
                    gameover_sound_played = False
                    penalty_timer_ms = 0
                    blink_timer_ms = 0
                    near_edge = False
                    gif_index = 0
                    gif_timer_ms = 0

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

        bounds = get_play_bounds(score)
        left, top, right, bottom = bounds
        food = ensure_food_in_bounds(food, snake, bounds)

        if game_over is None:
            new_head = [
                snake[0][0] + direction[0],
                snake[0][1] + direction[1],
            ]
            snake.insert(0, new_head)

            ate_food = food is not None and new_head == food
            if ate_food:
                bonus = 2 if is_pos_near_edge(food, bounds, margin_cells=2) else 1
                score += bonus

                bounds = get_play_bounds(score)
                left, top, right, bottom = bounds

                snake = [
                    seg
                    for seg in snake
                    if left <= seg[0] < right and top <= seg[1] < bottom
                ]

                if not snake:
                    game_over = "lost"
                elif score >= 10:
                    game_over = "won"
                else:
                    food = create_food(snake, bounds)
            else:
                snake.pop()

            if game_over is None:
                if (
                    new_head[0] < left
                    or new_head[0] >= right
                    or new_head[1] < top
                    or new_head[1] >= bottom
                ):
                    game_over = "lost"
                elif new_head in snake[1:]:
                    game_over = "lost"

            if game_over is None:
                near_edge = is_pos_near_edge(new_head, bounds, margin_cells=2)
                if near_edge:
                    penalty_timer_ms += dt_ms
                    if penalty_timer_ms >= EDGE_PENALTY_COOLDOWN_MS:
                        penalty_timer_ms = 0
                        score = max(0, score - 1)
                else:
                    penalty_timer_ms = 0
            else:
                near_edge = False

        if game_over == "lost" and not gameover_sound_played:
            if gameover_sound is not None:
                gameover_sound.play()
            elif use_music_fallback:
                pygame.mixer.music.play()
            gameover_sound_played = True

        upcoming_shrink = (score + 1) % POINTS_PER_SHRINK == 0 and game_over is None
        if upcoming_shrink:
            blink_timer_ms = (blink_timer_ms + dt_ms) % 600
        else:
            blink_timer_ms = 0

        screen.fill(BORDER_COLOR)
        pygame.draw.rect(
            screen,
            BLACK,
            (left, top, right - left, bottom - top),
        )

        if upcoming_shrink and blink_timer_ms < 300:
            pygame.draw.rect(
                screen,
                ORANGE,
                (left, top, right - left, bottom - top),
                width=CELL_SIZE,
            )

        if game_over is None and near_edge:
            pygame.draw.rect(
                screen,
                YELLOW,
                (left, top, right - left, bottom - top),
                width=3,
            )

        for idx, segment in enumerate(snake):
            seg_color = YELLOW if (idx == 0 and near_edge and game_over is None) else GREEN
            pygame.draw.rect(
                screen,
                seg_color,
                (segment[0], segment[1], CELL_SIZE, CELL_SIZE),
            )

        if food is not None:
            food_is_bonus = is_pos_near_edge(food, bounds, margin_cells=2)
            food_color = ORANGE if food_is_bonus else RED
            pygame.draw.rect(
                screen,
                food_color,
                (food[0], food[1], CELL_SIZE, CELL_SIZE),
            )

        score_text = font.render(f"Score: {score}  |  Speed: {current_fps} FPS", True, WHITE)
        screen.blit(score_text, (10, 10))

        if game_over is not None:
            if game_over == "won":
                message = f"You Win! Score: {score}"
            else:
                message = f"Game Over You Lost (Score: {score})"

            message_text = message_font.render(message, True, WHITE)
            restart_text = small_font.render(
                "Press Enter to restart or Esc to quit",
                True,
                WHITE,
            )

            screen.blit(
                message_text,
                message_text.get_rect(center=(WIDTH // 2, 75)),
            )
            screen.blit(
                restart_text,
                restart_text.get_rect(center=(WIDTH // 2, 110)),
            )

            if game_over == "won" and win_image is not None:
                screen.blit(
                    win_image,
                    win_image.get_rect(center=(WIDTH // 2, 235)),
                )

            if game_over == "lost" and gif_frames:
                gif_timer_ms += dt_ms
                _, current_duration = gif_frames[gif_index]
                if gif_timer_ms >= current_duration:
                    gif_timer_ms = 0
                    gif_index = (gif_index + 1) % len(gif_frames)

                current_surface, _ = gif_frames[gif_index]
                screen.blit(
                    current_surface,
                    current_surface.get_rect(center=(WIDTH // 2, 235)),
                )

        pygame.display.flip()

    pygame.quit()
    print("Thanks for Playing Snake")


if __name__ == "__main__":
    play_snake()