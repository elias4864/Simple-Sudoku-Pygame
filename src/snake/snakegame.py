from pathlib import Path
import random
from PIL import Image, ImageSequence
import pygame

WIDTH = 600
HEIGHT = 400
CELL_SIZE = 20
FPS = 10

BLACK = (18, 18, 18)
WHITE = (255, 255, 255)
GREEN = (70, 200, 90)
YELLOW = (240, 200, 60)
RED = (230, 60, 70)

EDGE_PENALTY_COOLDOWN_MS = 1000  # Alle 1 Sekunde in Randnähe -1 Punkt

GAMEOVER_SOUND_PATH = Path(__file__).resolve().parent / "gameover.wav"
GIF_PATH = Path(__file__).resolve().parents[2] / "Game Over.gif"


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
        [80, 100],
    ]
    direction = (CELL_SIZE, 0)
    food = create_food(snake)
    score = 0
    game_over = None
    return snake, direction, food, score, game_over


def play_snake():
    pygame.init()
    pygame.mixer.init()

    gameover_sound = None
    if GAMEOVER_SOUND_PATH.exists():
        try:
            gameover_sound = pygame.mixer.Sound(str(GAMEOVER_SOUND_PATH))
        except pygame.error as err:
            print(f"Warnung: Sound konnte nicht geladen werden: {err}")
    else:
        print(f"Hinweis: Keine Sounddatei unter {GAMEOVER_SOUND_PATH} gefunden.")

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake Game")
    print("Welcome to the Snake Game!")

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
    near_edge = False
    running = True

    while running:
        dt_ms = clock.tick(FPS)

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

        if game_over is None:
            new_head = [
                snake[0][0] + direction[0],
                snake[0][1] + direction[1],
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

            # Prüfung auf Randnähe und Bestrafung (nur solange noch im Spiel)
            if game_over is None:
                near_edge = (
                    new_head[0] <= 2 * CELL_SIZE
                    or new_head[0] >= WIDTH - 3 * CELL_SIZE
                    or new_head[1] <= 2 * CELL_SIZE
                    or new_head[1] >= HEIGHT - 3 * CELL_SIZE
                )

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
            gameover_sound_played = True

        screen.fill(BLACK)

        # Visuelle Warnzone am Rand anzeigen, wenn die Schlange zu nah ist
        if game_over is None and near_edge:
            pygame.draw.rect(
                screen,
                YELLOW,
                (0, 0, WIDTH, HEIGHT),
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
            pygame.draw.rect(
                screen,
                RED,
                (food[0], food[1], CELL_SIZE, CELL_SIZE),
            )

        score_text = font.render(f"Score: {score}", True, WHITE)
        screen.blit(score_text, (10, 10))

        if game_over is None and near_edge:
            warn_text = small_font.render("Too close to edge! -1 pt/s", True, YELLOW)
            screen.blit(warn_text, (10, 42))

        if game_over is not None:
            if game_over == "won":
                message = "You Win! Score: 10"
            else:
                message = f"Game Over You Lost(Score:{score})"

            message_text = message_font.render(message, True, WHITE)
            restart_text = small_font.render(
                "Press Enter to restart or Esc to quit",
                True,
                WHITE,
            )

            screen.blit(
                message_text,
                message_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 55)),
            )
            screen.blit(
                restart_text,
                restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)),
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
                    current_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 65)),
                )

        pygame.display.flip()

    pygame.quit()
    print("Thanks for Playing Snake")


if __name__ == "__main__":
    play_snake()