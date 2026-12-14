from datetime import datetime
import json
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
DARK_GREEN = (35, 130, 55)
YELLOW = (240, 200, 60)
ORANGE = (255, 145, 40)
RED = (230, 60, 70)
BORDER_COLOR = (75, 75, 85)
OBSTACLE_COLOR = (120, 125, 140)
GHOST_COLOR = (205, 195, 255)
CYAN = (80, 230, 245)
BLUE = (70, 145, 255)
ATTACKER_COLOR = (255, 65, 110)
ATTACKER_EYE_COLOR = (255, 240, 120)
LAVA_COLOR = (255, 70, 20)
LAVA_CORE_COLOR = (255, 210, 50)

SHRINK_PER_POINT = 1           # Kontinuierliches Schrumpfen bei jedem Punkt
SHRINK_PER_TEN_SEC = 1         # Zusätzliches Schrumpfen alle 10 Sekunden Spielzeit
SHRINK_STEP = CELL_SIZE        # Um 1 Zelle pro Seite nach innen
MIN_PLAY_WIDTH = 160
MIN_PLAY_HEIGHT = 120
EDGE_PENALTY_COOLDOWN_MS = 1000
CLASSIC_WIN_SCORE = 10
POWERUP_LIFETIME_MS = 7000
POWERUP_SPAWN_CHANCE = 0.35

ATTACKER_SPAWN_SCORE = 3
ATTACKER_MOVE_INTERVAL_MS = 220

LAVA_SPAWN_SCORE = 8           # Rand wird zu Lava ab 8 Punkten ...
LAVA_SPAWN_TIME_MS = 40_000    # ... oder nach 40 Sekunden (40000 ms)
LAVA_SPREAD_INTERVAL_MS = 3500
MAX_LAVA_CELLS = 14

POWERUP_TYPES = {
    "expand": {"color": BLUE, "label": "EXPAND", "duration_ms": 0},
    "slowmo": {"color": CYAN, "label": "SLOW-MO", "duration_ms": 5000},
    "ghost": {"color": GHOST_COLOR, "label": "GHOST", "duration_ms": 4500},
}

KEY_DIRECTIONS = {
    pygame.K_UP: (0, -CELL_SIZE),
    pygame.K_w: (0, -CELL_SIZE),
    pygame.K_DOWN: (0, CELL_SIZE),
    pygame.K_s: (0, CELL_SIZE),
    pygame.K_LEFT: (-CELL_SIZE, 0),
    pygame.K_a: (-CELL_SIZE, 0),
    pygame.K_RIGHT: (CELL_SIZE, 0),
    pygame.K_d: (CELL_SIZE, 0),
}

BASE_DIR = Path(__file__).resolve().parents[2]
SNAKE_DIR = Path(__file__).resolve().parent
ASSET_DIR = BASE_DIR / "assets"
GIF_PATH = ASSET_DIR / "images" / "Game Over.gif"
WELCOME_PATH = ASSET_DIR / "images" / "Welcome.gif"
WIN_IMAGE_PATH = ASSET_DIR / "images" / "Win2.gif"
HIGHSCORE_PATH = SNAKE_DIR / "snake_highscore.json"


def format_clock_duration(elapsed_ms: int) -> str:
    """Formatiert verstrichene Millisekunden als MM:SS."""
    total_seconds = max(0, elapsed_ms // 1000)
    minutes, seconds = divmod(total_seconds, 60)
    return f"{minutes:02d}:{seconds:02d}"


def current_real_clock() -> str:
    """Gibt die aktuelle Systemuhrzeit im Format HH:MM:SS zurück."""
    return datetime.now().strftime("%H:%M:%S")


def find_sound_file(preferred_name: str, patterns: list[str]) -> Path:
    """Sucht zuerst im Snake-Ordner und danach rekursiv im Projekt nach einer Audiodatei."""
    direct = SNAKE_DIR / preferred_name
    if direct.exists():
        return direct

    root_direct = BASE_DIR / preferred_name
    if root_direct.exists():
        return root_direct

    for pattern in patterns:
        matches = list(BASE_DIR.rglob(pattern))
        if matches:
            return matches[0]
    return direct


WELCOME_SOUND_PATH = find_sound_file(
    "welcome.mp3",
    ["*welcome*.mp3", "*welcome*.wav", "*intro*.mp3"],
)
GAMEOVER_SOUND_PATH = find_sound_file(
    "universfield-game-over-deep-male-voice-clip-352695.mp3",
    ["*game-over*.mp3", "*gameover*.mp3"],
)
VICTORY_SOUND_PATH = find_sound_file(
    "emand_edroff-victory-bell-success-fanfare-576275.mp3",
    ["*victory*.mp3", "*win*.mp3"],
)


def load_sound_asset(path: Path):
    """Lädt eine Audiodatei als pygame.mixer.Sound (oder gibt None zurück)."""
    if not path.exists():
        print(f"Hinweis: Keine Sounddatei unter {path} gefunden.")
        return None
    try:
        sound = pygame.mixer.Sound(str(path))
        sound.set_volume(1.0)
        print(f"Erfolg: Sound geladen ({path.name})")
        return sound
    except pygame.error as err:
        print(f"Warnung: Sound {path.name} konnte nicht geladen werden ({err}).")
        return None


def play_sound_or_music(sound_obj, path: Path) -> None:
    """Spielt ein Sound-Objekt ab oder nutzt mixer.music als Fallback."""
    if sound_obj is not None:
        sound_obj.play()
        return
    if path.exists():
        try:
            pygame.mixer.music.load(str(path))
            pygame.mixer.music.set_volume(1.0)
            pygame.mixer.music.play()
        except pygame.error as err:
            print(f"Fehler beim Abspielen von {path.name}: {err}")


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

            surface = pygame.image.fromstring(
                rgba_frame.tobytes(), rgba_frame.size, rgba_frame.mode
            ).convert_alpha()
            duration_ms = frame.info.get("duration", 100)
            frames.append((surface, max(duration_ms, 20)))

        print(f"Erfolg: GIF geladen ({path.name}, {len(frames)} Frames)")
        return frames
    except Exception as err:
        print(f"Fehler beim Laden des GIFs {path}: {err}")
        return []


def draw_gif_animation(screen, frames, gif_index: int, gif_timer_ms: int, dt_ms: int, center: tuple[int, int]):
    """Aktualisiert und zeichnet den aktuellen Frame einer GIF-Animation."""
    if not frames:
        return gif_index, gif_timer_ms

    gif_timer_ms += dt_ms
    _, current_duration = frames[gif_index]
    if gif_timer_ms >= current_duration:
        gif_timer_ms = 0
        gif_index = (gif_index + 1) % len(frames)

    current_surface, _ = frames[gif_index]
    screen.blit(current_surface, current_surface.get_rect(center=center))
    return gif_index, gif_timer_ms


def load_highscores() -> dict[str, int]:
    """Lädt gespeicherte Highscores aus der JSON-Datei."""
    default_scores = {"endless_best": 0, "classic_wins": 0}
    if not HIGHSCORE_PATH.exists():
        return default_scores
    try:
        data = json.loads(HIGHSCORE_PATH.read_text(encoding="utf-8"))
        return {
            "endless_best": int(data.get("endless_best", 0)),
            "classic_wins": int(data.get("classic_wins", 0)),
        }
    except (OSError, ValueError, TypeError):
        return default_scores


def save_highscores(scores: dict[str, int]) -> None:
    """Speichert die Highscores persistent in einer JSON-Datei."""
    try:
        HIGHSCORE_PATH.write_text(json.dumps(scores, indent=2), encoding="utf-8")
    except OSError as err:
        print(f"Hinweis: Highscore konnte nicht gespeichert werden: {err}")


def get_shrink_steps(score: int, elapsed_ms: int = 0, shrink_reduction: int = 0) -> int:
    """Berechnet das kontinuierliche Schrumpfen anhand von Punkten und Spielzeit."""
    time_steps = (max(0, elapsed_ms) // 10_000) * SHRINK_PER_TEN_SEC
    raw_steps = max(0, score * SHRINK_PER_POINT + time_steps - shrink_reduction)
    return raw_steps


def get_play_bounds(score: int, elapsed_ms: int = 0, shrink_reduction: int = 0):
    """Gibt (left, top, right, bottom) des aktuellen aktiven Spielbereichs zurück."""
    steps = get_shrink_steps(score, elapsed_ms, shrink_reduction)
    max_shrink_x = max(0, (WIDTH - MIN_PLAY_WIDTH) // 2)
    max_shrink_y = max(0, (HEIGHT - MIN_PLAY_HEIGHT) // 2)

    shrink_x = min(steps * SHRINK_STEP, max_shrink_x)
    shrink_y = min(steps * SHRINK_STEP, max_shrink_y)

    left = (shrink_x // CELL_SIZE) * CELL_SIZE
    top = (shrink_y // CELL_SIZE) * CELL_SIZE
    right = max(left + CELL_SIZE, WIDTH - left)
    bottom = max(top + CELL_SIZE, HEIGHT - top)
    return left, top, right, bottom


def draw_perimeter_border_or_lava(screen, bounds, lava_active: bool, blink_timer_ms: int):
    """Zeichnet den geschrumpften Rand entweder als Rahmen oder komplett als glühende Lava."""
    left, top, right, bottom = bounds
    pulse = (blink_timer_ms // 200) % 2 == 0

    if not lava_active:
        pygame.draw.rect(screen, BORDER_COLOR, (0, 0, WIDTH, HEIGHT))
        pygame.draw.rect(screen, BLACK, (left, top, right - left, bottom - top))
        return

    screen.fill(LAVA_COLOR)
    pygame.draw.rect(screen, BLACK, (left, top, right - left, bottom - top))

    # Glühende Lava-Kacheln entlang des gesamten äußeren Randbereichs zeichnen
    for y in range(0, HEIGHT, CELL_SIZE):
        for x in range(0, WIDTH, CELL_SIZE):
            if not (left <= x < right and top <= y < bottom):
                pad = 4 if pulse else 6
                pygame.draw.rect(screen, LAVA_COLOR, (x, y, CELL_SIZE, CELL_SIZE))
                pygame.draw.rect(
                    screen,
                    LAVA_CORE_COLOR,
                    (x + pad, y + pad, CELL_SIZE - 2 * pad, CELL_SIZE - 2 * pad),
                    border_radius=3,
                )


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


def get_free_cells(bounds, occupied: list[list[int]]):
    """Gibt alle freien Gitterkoordinaten innerhalb von bounds zurück."""
    left, top, right, bottom = bounds
    return [
        [x, y]
        for x in range(left, right, CELL_SIZE)
        for y in range(top, bottom, CELL_SIZE)
        if [x, y] not in occupied
    ]


def is_in_bounds(pos, bounds) -> bool:
    left, top, right, bottom = bounds
    return left <= pos[0] < right and top <= pos[1] < bottom


def spawn_lava_cells(snake, bounds, food=None, powerup=None, obstacles=None, attacker_segments=None, lava=None, count: int = 3):
    """Erzeugt zusätzliche Lava-Felder im Spielfeld mit Sicherheitsabstand zum Schlangenkopf."""
    existing = list(lava or [])
    if len(existing) >= MAX_LAVA_CELLS:
        return existing

    occupied = list(snake) + (obstacles or []) + (attacker_segments or []) + existing
    if food is not None:
        occupied.append(food)
    if powerup is not None:
        occupied.append(powerup["pos"])

    head_x, head_y = snake[0]
    free = get_free_cells(bounds, occupied)
    safe_cells = [
        cell for cell in free if abs(cell[0] - head_x) + abs(cell[1] - head_y) >= 4 * CELL_SIZE
    ]
    pool = safe_cells if safe_cells else free

    added = 0
    while pool and len(existing) < MAX_LAVA_CELLS and added < count:
        chosen = random.choice(pool)
        pool.remove(chosen)
        existing.append(chosen)
        added += 1

    return existing


def draw_lava(screen, lava: list[list[int]], blink_timer_ms: int):
    """Zeichnet glühende Lava-Felder im inneren Spielbereich."""
    pulse = (blink_timer_ms // 250) % 2 == 0
    for lx, ly in lava:
        rect = pygame.Rect(lx, ly, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, LAVA_COLOR, rect, border_radius=4)
        inner_pad = 4 if pulse else 6
        inner = pygame.Rect(lx + inner_pad, ly + inner_pad, CELL_SIZE - 2 * inner_pad, CELL_SIZE - 2 * inner_pad)
        pygame.draw.rect(screen, LAVA_CORE_COLOR, inner, border_radius=3)


def create_food(snake, bounds, obstacles=None, powerup=None, attacker_segments=None, lava=None):
    occupied = list(snake) + (obstacles or []) + (attacker_segments or []) + (lava or [])
    if powerup is not None:
        occupied.append(powerup["pos"])
    free_cells = get_free_cells(bounds, occupied)
    return random.choice(free_cells) if free_cells else None


def create_powerup(snake, bounds, food, obstacles=None, attacker_segments=None, lava=None):
    """Erzeugt zufällig eines der Spezial-Power-Ups auf einem freien Feld."""
    occupied = list(snake) + (obstacles or []) + (attacker_segments or []) + (lava or [])
    if food is not None:
        occupied.append(food)
    free_cells = get_free_cells(bounds, occupied)
    if not free_cells:
        return None
    kind = random.choice(list(POWERUP_TYPES.keys()))
    return {"pos": random.choice(free_cells), "kind": kind, "ttl_ms": POWERUP_LIFETIME_MS}


def create_obstacle(snake, bounds, food, powerup, obstacles, attacker_segments=None, lava=None):
    """Erzeugt einen Steinblock mit Sicherheitsabstand zum Schlangenkopf."""
    occupied = list(snake) + obstacles + (attacker_segments or []) + (lava or [])
    if food is not None:
        occupied.append(food)
    if powerup is not None:
        occupied.append(powerup["pos"])

    head_x, head_y = snake[0]
    candidates = [
        cell
        for cell in get_free_cells(bounds, occupied)
        if abs(cell[0] - head_x) + abs(cell[1] - head_y) >= 3 * CELL_SIZE
    ]
    return random.choice(candidates) if candidates else None


def create_attacker(snake, bounds, food=None, powerup=None, obstacles=None, lava=None):
    """Erzeugt einen 2-Segment-Attacker mit Abstand zum Schlangenkopf."""
    occupied = list(snake) + (obstacles or []) + (lava or [])
    if food is not None:
        occupied.append(food)
    if powerup is not None:
        occupied.append(powerup["pos"])

    head_x, head_y = snake[0]
    candidates = [
        cell
        for cell in get_free_cells(bounds, occupied)
        if abs(cell[0] - head_x) + abs(cell[1] - head_y) >= 5 * CELL_SIZE
    ]
    if not candidates:
        candidates = get_free_cells(bounds, occupied)
    if not candidates:
        return None

    spawn = random.choice(candidates)
    tail = [spawn[0] - CELL_SIZE, spawn[1]]
    if not is_in_bounds(tail, bounds) or tail in occupied:
        tail = list(spawn)
    return {
        "segments": [spawn, tail],
        "dir": (CELL_SIZE, 0),
        "move_timer_ms": 0,
    }


def step_attacker(attacker: dict, snake: list[list[int]], bounds, obstacles: list[list[int]], lava=None):
    """Bewegt den Attacker gezielt in Richtung Schlangenkopf und vermeidet Hindernisse/Lava."""
    segments = attacker["segments"]
    if not segments:
        return

    lava_set = lava or []
    head_x, head_y = segments[0]
    target_x, target_y = snake[0]
    possible_dirs = [
        (CELL_SIZE, 0),
        (-CELL_SIZE, 0),
        (0, CELL_SIZE),
        (0, -CELL_SIZE),
    ]

    valid_moves = []
    for dx, dy in possible_dirs:
        nxt = [head_x + dx, head_y + dy]
        if not is_in_bounds(nxt, bounds):
            continue
        if nxt in obstacles or nxt in segments[:-1] or nxt in lava_set:
            continue
        dist = abs(nxt[0] - target_x) + abs(nxt[1] - target_y)
        valid_moves.append((dist, (dx, dy), nxt))

    if not valid_moves:
        return

    valid_moves.sort(key=lambda item: item[0])
    if random.random() < 0.8 or len(valid_moves) == 1:
        _, chosen_dir, chosen_pos = valid_moves[0]
    else:
        _, chosen_dir, chosen_pos = random.choice(valid_moves[: min(3, len(valid_moves))])

    attacker["dir"] = chosen_dir
    segments.insert(0, chosen_pos)
    segments.pop()


def draw_attacker(screen, attacker: dict | None):
    """Zeichnet den Attacker-Bot mit leuchtenden Augen."""
    if not attacker or not attacker.get("segments"):
        return
    segs = attacker["segments"]
    for idx, seg in enumerate(segs):
        rect = pygame.Rect(seg[0], seg[1], CELL_SIZE, CELL_SIZE)
        color = ATTACKER_COLOR if idx == 0 else (180, 40, 80)
        pygame.draw.rect(screen, color, rect, border_radius=4 if idx == 0 else 2)
        if idx == 0:
            dx, dy = attacker.get("dir", (CELL_SIZE, 0))
            cx, cy = rect.center
            if dx > 0:
                eyes = [(cx + 4, cy - 4), (cx + 4, cy + 4)]
            elif dx < 0:
                eyes = [(cx - 4, cy - 4), (cx - 4, cy + 4)]
            elif dy < 0:
                eyes = [(cx - 4, cy - 4), (cx + 4, cy - 4)]
            else:
                eyes = [(cx - 4, cy + 4), (cx + 4, cy + 4)]
            for ex, ey in eyes:
                pygame.draw.circle(screen, ATTACKER_EYE_COLOR, (ex, ey), 2)


def ensure_food_in_bounds(food, snake, bounds, obstacles=None, powerup=None, attacker_segments=None, lava=None):
    """Stellt sicher, dass das Futter immer auf einem gültigen freien Feld liegt."""
    if (
        food is None
        or food in snake
        or (obstacles and food in obstacles)
        or (attacker_segments and food in attacker_segments)
        or (lava and food in lava)
        or not is_in_bounds(food, bounds)
    ):
        return create_food(snake, bounds, obstacles, powerup, attacker_segments, lava)
    return food


def spawn_particles(pos: list[int], color: tuple[int, int, int], count: int = 10):
    """Erzeugt Partikel-Effekte an einer gefressenen Zelle."""
    cx = pos[0] + CELL_SIZE // 2
    cy = pos[1] + CELL_SIZE // 2
    particles = []
    for _ in range(count):
        particles.append({
            "x": float(cx),
            "y": float(cy),
            "vx": random.uniform(-0.16, 0.16),
            "vy": random.uniform(-0.16, 0.16),
            "life_ms": 360,
            "max_life_ms": 360,
            "color": color,
        })
    return particles


def update_and_draw_particles(screen, particles: list[dict], dt_ms: int):
    """Bewegt und zeichnet aktive Partikel; entfernt abgelaufene."""
    alive = []
    for p in particles:
        p["life_ms"] -= dt_ms
        if p["life_ms"] <= 0:
            continue
        p["x"] += p["vx"] * dt_ms
        p["y"] += p["vy"] * dt_ms
        size = max(2, int(6 * (p["life_ms"] / p["max_life_ms"])))
        pygame.draw.rect(screen, p["color"], (int(p["x"] - size / 2), int(p["y"] - size / 2), size, size))
        alive.append(p)
    return alive


def draw_snake(screen, snake: list[list[int]], direction: tuple[int, int], near_edge: bool, ghost_active: bool, game_over):
    """Zeichnet die Schlange mit Farbverlauf, Geist-Effekt und Augen am Kopf."""
    total = max(1, len(snake))
    for idx, segment in enumerate(snake):
        if ghost_active:
            seg_color = WHITE if idx == 0 else GHOST_COLOR
        elif idx == 0 and near_edge and game_over is None:
            seg_color = YELLOW
        else:
            ratio = idx / total
            seg_color = (
                int(GREEN[0] * (1 - ratio) + DARK_GREEN[0] * ratio),
                int(GREEN[1] * (1 - ratio) + DARK_GREEN[1] * ratio),
                int(GREEN[2] * (1 - ratio) + DARK_GREEN[2] * ratio),
            )

        rect = pygame.Rect(segment[0], segment[1], CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, seg_color, rect, border_radius=4 if idx == 0 else 2)

        if idx == 0:
            draw_snake_eyes(screen, rect, direction)


def draw_snake_eyes(screen, head_rect: pygame.Rect, direction: tuple[int, int]):
    """Zeichnet zwei kleine Augen in Blickrichtung der Schlange."""
    dx, dy = direction
    cx, cy = head_rect.center
    if dx > 0:
        eyes = [(cx + 4, cy - 4), (cx + 4, cy + 4)]
    elif dx < 0:
        eyes = [(cx - 4, cy - 4), (cx - 4, cy + 4)]
    elif dy < 0:
        eyes = [(cx - 4, cy - 4), (cx + 4, cy - 4)]
    else:
        eyes = [(cx - 4, cy + 4), (cx + 4, cy + 4)]

    for ex, ey in eyes:
        pygame.draw.circle(screen, BLACK, (ex, ey), 2)


def queue_direction(direction_queue: list[tuple[int, int]], current_dir: tuple[int, int], new_dir: tuple[int, int]):
    """Fügt eine gültige neue Richtung in den Eingabe-Puffer ein (max. 2 Züge)."""
    if len(direction_queue) >= 2:
        return
    last_dir = direction_queue[-1] if direction_queue else current_dir
    if new_dir == last_dir:
        return
    if (new_dir[0] + last_dir[0], new_dir[1] + last_dir[1]) == (0, 0):
        return
    direction_queue.append(new_dir)


def reset_game(mode: str = "classic"):
    snake = [
        [200, 200],
        [180, 200],
        [160, 200],
    ]
    direction = (CELL_SIZE, 0)
    score = 0
    shrink_reduction = 0
    elapsed_ms = 0
    bounds = get_play_bounds(score, elapsed_ms, shrink_reduction)
    food = create_food(snake, bounds)
    return {
        "mode": mode,
        "snake": snake,
        "direction": direction,
        "direction_queue": [],
        "food": food,
        "powerup": None,
        "obstacles": [],
        "attacker": None,
        "lava": [],
        "lava_active": False,
        "lava_timer_ms": 0,
        "particles": [],
        "score": score,
        "shrink_reduction": shrink_reduction,
        "foods_eaten": 0,
        "elapsed_ms": elapsed_ms,
        "slowmo_timer_ms": 0,
        "ghost_timer_ms": 0,
        "penalty_timer_ms": 0,
        "blink_timer_ms": 0,
        "near_edge": False,
        "paused": False,
        "game_over": None,
        "end_sound_played": False,
        "gif_index": 0,
        "gif_timer_ms": 0,
    }


def draw_menu(
    screen,
    fonts: dict,
    selected_mode: str,
    highscores: dict[str, int],
    welcome_frames: list,
    menu_gif_state: dict,
    dt_ms: int,
):
    """Zeichnet das Start- und Modus-Auswahlmenü inklusive Welcome-GIF."""
    screen.fill(BLACK)
    pygame.draw.rect(screen, BORDER_COLOR, (16, 16, WIDTH - 32, HEIGHT - 32), width=3, border_radius=8)

    title = fonts["message"].render("SNAKE - MASTER EDITION", True, GREEN)
    screen.blit(title, title.get_rect(center=(WIDTH // 2, 42)))

    if welcome_frames:
        menu_gif_state["index"], menu_gif_state["timer_ms"] = draw_gif_animation(
            screen,
            welcome_frames,
            menu_gif_state["index"],
            menu_gif_state["timer_ms"],
            dt_ms,
            (WIDTH // 2, 92),
        )
        mode_y = 148
    else:
        mode_y = 104

    classic_color = YELLOW if selected_mode == "classic" else WHITE
    endless_color = YELLOW if selected_mode == "endless" else WHITE

    opt1 = fonts["main"].render(f"[1] Klassisch (Ziel: {CLASSIC_WIN_SCORE} Pkt)", True, classic_color)
    opt2 = fonts["main"].render(f"[2] Endlos-Modus (Best: {highscores['endless_best']})", True, endless_color)
    screen.blit(opt1, opt1.get_rect(center=(WIDTH // 2, mode_y)))
    screen.blit(opt2, opt2.get_rect(center=(WIDTH // 2, mode_y + 30)))

    info_lines = [
        ("Steuerung: Pfeile / WASD  |  Pause: P oder Leertaste", WHITE),
        (f"Rand schrumpft stetig & wird ab {LAVA_SPAWN_SCORE} Pkt / {LAVA_SPAWN_TIME_MS // 1000}s zu LAVA", LAVA_COLOR),
        ("Blau = Expand  |  Cyan = Slow-Mo  |  Weiß = Ghost", GHOST_COLOR),
        (f"Attacker ab {ATTACKER_SPAWN_SCORE} Pkt  |  Uhrzeit: {current_real_clock()}", YELLOW),
        ("ENTER = Starten   |   ESC = Beenden", YELLOW),
    ]
    y = mode_y + 64
    for text, color in info_lines:
        surf = fonts["small"].render(text, True, color)
        screen.blit(surf, surf.get_rect(center=(WIDTH // 2, y)))
        y += 26


def play_snake():
    pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
    pygame.init()

    if not pygame.mixer.get_init():
        pygame.mixer.init()

    welcome_sound = load_sound_asset(WELCOME_SOUND_PATH)
    gameover_sound = load_sound_asset(GAMEOVER_SOUND_PATH)
    victory_sound = load_sound_asset(VICTORY_SOUND_PATH)

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake Game – Master Edition")
    print("Welcome to the Snake Game!")

    welcome_frames = load_gif_frames(WELCOME_PATH, size=(160, 72))
    win_frames = load_gif_frames(WIN_IMAGE_PATH, size=(220, 140))
    gameover_frames = load_gif_frames(GIF_PATH, size=(120, 120))
    highscores = load_highscores()

    clock = pygame.time.Clock()
    fonts = {
        "main": pygame.font.Font(None, 30),
        "message": pygame.font.Font(None, 40),
        "small": pygame.font.Font(None, 24),
    }

    in_menu = True
    welcome_sound_played = False
    selected_mode = "classic"
    menu_gif_state = {"index": 0, "timer_ms": 0}
    state = reset_game(selected_mode)
    running = True

    while running:
        if in_menu:
            if not welcome_sound_played:
                play_sound_or_music(welcome_sound, WELCOME_SOUND_PATH)
                welcome_sound_played = True

            dt_ms = clock.tick(30)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_1:
                        selected_mode = "classic"
                    elif event.key == pygame.K_2:
                        selected_mode = "endless"
                    elif event.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                        selected_mode = "endless" if selected_mode == "classic" else "classic"
                    elif event.key == pygame.K_RETURN:
                        state = reset_game(selected_mode)
                        in_menu = False

            draw_menu(screen, fonts, selected_mode, highscores, welcome_frames, menu_gif_state, dt_ms)
            pygame.display.flip()
            continue

        steps = get_shrink_steps(state["score"], state["elapsed_ms"], state["shrink_reduction"])
        current_fps = BASE_FPS if state["slowmo_timer_ms"] > 0 else min(MAX_FPS, BASE_FPS + steps // 2)
        dt_ms = clock.tick(current_fps)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_m and state["game_over"] is not None:
                    in_menu = True
                    welcome_sound_played = False
                elif state["game_over"] is not None and event.key == pygame.K_RETURN:
                    state = reset_game(state["mode"])
                elif state["game_over"] is None and event.key in (pygame.K_p, pygame.K_SPACE):
                    state["paused"] = not state["paused"]
                elif state["game_over"] is None and not state["paused"] and event.key in KEY_DIRECTIONS:
                    queue_direction(state["direction_queue"], state["direction"], KEY_DIRECTIONS[event.key])

        if not running:
            break

        bounds = get_play_bounds(state["score"], state["elapsed_ms"], state["shrink_reduction"])
        left, top, right, bottom = bounds
        state["lava"] = [cell for cell in state["lava"] if is_in_bounds(cell, bounds)]
        attacker_segs = state["attacker"]["segments"] if state["attacker"] else []
        state["food"] = ensure_food_in_bounds(
            state["food"], state["snake"], bounds, state["obstacles"], state["powerup"], attacker_segs, state["lava"]
        )

        if state["game_over"] is None and not state["paused"]:
            state["elapsed_ms"] += dt_ms

            if state["direction_queue"]:
                state["direction"] = state["direction_queue"].pop(0)

            state["slowmo_timer_ms"] = max(0, state["slowmo_timer_ms"] - dt_ms)
            state["ghost_timer_ms"] = max(0, state["ghost_timer_ms"] - dt_ms)

            if state["powerup"] is not None:
                state["powerup"]["ttl_ms"] -= dt_ms
                if state["powerup"]["ttl_ms"] <= 0 or not is_in_bounds(state["powerup"]["pos"], bounds):
                    state["powerup"] = None

            if state["score"] >= LAVA_SPAWN_SCORE or state["elapsed_ms"] >= LAVA_SPAWN_TIME_MS:
                if not state["lava_active"]:
                    state["lava_active"] = True
                    state["lava"] = spawn_lava_cells(
                        state["snake"],
                        bounds,
                        state["food"],
                        state["powerup"],
                        state["obstacles"],
                        state["attacker"]["segments"] if state["attacker"] else None,
                        state["lava"],
                        count=3,
                    )
                else:
                    state["lava_timer_ms"] += dt_ms
                    if state["lava_timer_ms"] >= LAVA_SPREAD_INTERVAL_MS:
                        state["lava_timer_ms"] = 0
                        state["lava"] = spawn_lava_cells(
                            state["snake"],
                            bounds,
                            state["food"],
                            state["powerup"],
                            state["obstacles"],
                            state["attacker"]["segments"] if state["attacker"] else None,
                            state["lava"],
                            count=2,
                        )

            if state["score"] >= ATTACKER_SPAWN_SCORE:
                if state["attacker"] is None:
                    state["attacker"] = create_attacker(
                        state["snake"], bounds, state["food"], state["powerup"], state["obstacles"], state["lava"]
                    )
                else:
                    state["attacker"]["segments"] = [
                        seg for seg in state["attacker"]["segments"] if is_in_bounds(seg, bounds)
                    ]
                    if not state["attacker"]["segments"]:
                        state["attacker"] = create_attacker(
                            state["snake"], bounds, state["food"], state["powerup"], state["obstacles"], state["lava"]
                        )
            else:
                state["attacker"] = None

            new_head = [
                state["snake"][0][0] + state["direction"][0],
                state["snake"][0][1] + state["direction"][1],
            ]

            ghost_active = state["ghost_timer_ms"] > 0
            if ghost_active:
                if new_head[0] < left:
                    new_head[0] = right - CELL_SIZE
                elif new_head[0] >= right:
                    new_head[0] = left
                if new_head[1] < top:
                    new_head[1] = bottom - CELL_SIZE
                elif new_head[1] >= bottom:
                    new_head[1] = top

            state["snake"].insert(0, new_head)

            ate_food = state["food"] is not None and new_head == state["food"]
            ate_powerup = state["powerup"] is not None and new_head == state["powerup"]["pos"]

            if ate_powerup:
                kind = state["powerup"]["kind"]
                pu_info = POWERUP_TYPES[kind]
                state["particles"].extend(spawn_particles(new_head, pu_info["color"], count=12))
                if kind == "expand":
                    state["shrink_reduction"] += 3
                elif kind == "slowmo":
                    state["slowmo_timer_ms"] = pu_info["duration_ms"]
                elif kind == "ghost":
                    state["ghost_timer_ms"] = pu_info["duration_ms"]
                state["powerup"] = None

            if ate_food:
                bonus = 2 if is_pos_near_edge(state["food"], bounds, margin_cells=2) else 1
                state["particles"].extend(
                    spawn_particles(state["food"], ORANGE if bonus == 2 else RED, count=10)
                )
                state["score"] += bonus
                state["foods_eaten"] += 1

                bounds = get_play_bounds(state["score"], state["elapsed_ms"], state["shrink_reduction"])
                left, top, right, bottom = bounds

                state["snake"] = [seg for seg in state["snake"] if is_in_bounds(seg, bounds)]
                state["obstacles"] = [obs for obs in state["obstacles"] if is_in_bounds(obs, bounds)]
                state["lava"] = [cell for cell in state["lava"] if is_in_bounds(cell, bounds)]

                if not state["snake"]:
                    state["game_over"] = "lost"
                elif state["mode"] == "classic" and state["score"] >= CLASSIC_WIN_SCORE:
                    state["game_over"] = "won"
                    highscores["classic_wins"] += 1
                    save_highscores(highscores)
                else:
                    if state["mode"] == "endless":
                        if state["score"] > highscores["endless_best"]:
                            highscores["endless_best"] = state["score"]
                            save_highscores(highscores)
                        target_obs = min(8, state["score"] // 4)
                        if len(state["obstacles"]) < target_obs:
                            obs = create_obstacle(
                                state["snake"],
                                bounds,
                                state["food"],
                                state["powerup"],
                                state["obstacles"],
                                state["attacker"]["segments"] if state["attacker"] else None,
                                state["lava"],
                            )
                            if obs is not None:
                                state["obstacles"].append(obs)

                    attacker_segs = state["attacker"]["segments"] if state["attacker"] else []
                    state["food"] = create_food(
                        state["snake"], bounds, state["obstacles"], state["powerup"], attacker_segs, state["lava"]
                    )
                    if state["powerup"] is None and random.random() < POWERUP_SPAWN_CHANCE:
                        state["powerup"] = create_powerup(
                            state["snake"], bounds, state["food"], state["obstacles"], attacker_segs, state["lava"]
                        )
            else:
                state["snake"].pop()

            if state["game_over"] is None and state["attacker"] is not None:
                atk_interval = (
                    int(ATTACKER_MOVE_INTERVAL_MS * 1.4)
                    if state["slowmo_timer_ms"] > 0
                    else ATTACKER_MOVE_INTERVAL_MS
                )
                state["attacker"]["move_timer_ms"] += dt_ms
                if state["attacker"]["move_timer_ms"] >= atk_interval:
                    state["attacker"]["move_timer_ms"] = 0
                    step_attacker(state["attacker"], state["snake"], bounds, state["obstacles"], state["lava"])

            if state["game_over"] is None and not ghost_active:
                atk_segs = state["attacker"]["segments"] if state["attacker"] else []
                if not is_in_bounds(new_head, bounds):
                    state["game_over"] = "lost"
                elif (
                    new_head in state["snake"][1:]
                    or new_head in state["obstacles"]
                    or new_head in atk_segs
                    or new_head in state["lava"]
                ):
                    state["game_over"] = "lost"
                elif atk_segs and atk_segs[0] in state["snake"]:
                    state["game_over"] = "lost"

            if state["game_over"] is None:
                state["near_edge"] = is_pos_near_edge(new_head, bounds, margin_cells=2)
                if state["near_edge"]:
                    state["penalty_timer_ms"] += dt_ms
                    if state["penalty_timer_ms"] >= EDGE_PENALTY_COOLDOWN_MS:
                        state["penalty_timer_ms"] = 0
                        state["score"] = max(0, state["score"] - 1)
                else:
                    state["penalty_timer_ms"] = 0
            else:
                state["near_edge"] = False

        if state["game_over"] is not None and not state["end_sound_played"]:
            if state["game_over"] == "lost":
                play_sound_or_music(gameover_sound, GAMEOVER_SOUND_PATH)
            elif state["game_over"] == "won":
                play_sound_or_music(victory_sound, VICTORY_SOUND_PATH)
            state["end_sound_played"] = True

        if not state["paused"]:
            state["blink_timer_ms"] = (state["blink_timer_ms"] + dt_ms) % 600

        # Rendering
        draw_perimeter_border_or_lava(screen, bounds, state["lava_active"], state["blink_timer_ms"])

        if state["game_over"] is None and state["near_edge"]:
            pygame.draw.rect(screen, YELLOW, (left, top, right - left, bottom - top), width=3)

        if state["lava"]:
            draw_lava(screen, state["lava"], state["blink_timer_ms"])

        for obs in state["obstacles"]:
            pygame.draw.rect(screen, OBSTACLE_COLOR, (obs[0], obs[1], CELL_SIZE, CELL_SIZE), border_radius=3)

        draw_attacker(screen, state["attacker"])

        draw_snake(
            screen,
            state["snake"],
            state["direction"],
            state["near_edge"],
            state["ghost_timer_ms"] > 0,
            state["game_over"],
        )

        if state["food"] is not None:
            food_is_bonus = is_pos_near_edge(state["food"], bounds, margin_cells=2)
            food_color = ORANGE if food_is_bonus else RED
            pygame.draw.rect(
                screen, food_color, (state["food"][0], state["food"][1], CELL_SIZE, CELL_SIZE), border_radius=5
            )

        if state["powerup"] is not None:
            pu = state["powerup"]
            pu_color = POWERUP_TYPES[pu["kind"]]["color"]
            pygame.draw.rect(
                screen, pu_color, (pu["pos"][0] + 2, pu["pos"][1] + 2, CELL_SIZE - 4, CELL_SIZE - 4), border_radius=6
            )

        state["particles"] = update_and_draw_particles(
            screen, state["particles"], dt_ms if not state["paused"] else 0
        )

        # HUD: Score & Clock
        mode_tag = f"Best: {highscores['endless_best']}" if state["mode"] == "endless" else f"Ziel: {CLASSIC_WIN_SCORE}"
        hazards = []
        if state["attacker"]:
            hazards.append("ATTACKER")
        if state["lava_active"]:
            hazards.append("RAND=LAVA")
        hazard_tag = f"  |  {' + '.join(hazards)}" if hazards else ""

        score_text = fonts["main"].render(
            f"Score: {state['score']} ({mode_tag}){hazard_tag}", True, WHITE
        )
        screen.blit(score_text, (10, 8))

        clock_text = fonts["main"].render(
            f"Clock: {format_clock_duration(state['elapsed_ms'])}  |  {current_real_clock()}",
            True,
            CYAN,
        )
        screen.blit(clock_text, clock_text.get_rect(topright=(WIDTH - 10, 8)))

        active_effects = []
        if state["slowmo_timer_ms"] > 0:
            active_effects.append(f"SLOW {state['slowmo_timer_ms'] / 1000:.1f}s")
        if state["ghost_timer_ms"] > 0:
            active_effects.append(f"GHOST {state['ghost_timer_ms'] / 1000:.1f}s")
        if state["near_edge"] and state["game_over"] is None:
            rem_s = max(0.0, (EDGE_PENALTY_COOLDOWN_MS - state["penalty_timer_ms"]) / 1000)
            active_effects.append(f"RAND -{rem_s:.1f}s")

        if active_effects:
            fx_surf = fonts["small"].render("  |  ".join(active_effects), True, YELLOW)
            screen.blit(fx_surf, (10, 36))

        if state["paused"] and state["game_over"] is None:
            pause_surf = fonts["message"].render("PAUSE", True, YELLOW)
            screen.blit(pause_surf, pause_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

        if state["game_over"] is not None:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 165))
            screen.blit(overlay, (0, 0))

            if state["game_over"] == "won":
                msg = fonts["message"].render("GEWONNEN!", True, GREEN)
                state["gif_index"], state["gif_timer_ms"] = draw_gif_animation(
                    screen,
                    win_frames,
                    state["gif_index"],
                    state["gif_timer_ms"],
                    dt_ms,
                    (WIDTH // 2, HEIGHT // 2 - 45),
                )
            else:
                msg = fonts["message"].render("GAME OVER", True, RED)
                state["gif_index"], state["gif_timer_ms"] = draw_gif_animation(
                    screen,
                    gameover_frames,
                    state["gif_index"],
                    state["gif_timer_ms"],
                    dt_ms,
                    (WIDTH // 2, HEIGHT // 2 - 45),
                )

            screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 42)))

            time_summary = fonts["small"].render(
                f"Spielzeit: {format_clock_duration(state['elapsed_ms'])}  |  Ende: {current_real_clock()}",
                True,
                CYAN,
            )
            screen.blit(time_summary, time_summary.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 74)))

            sub = fonts["small"].render(
                "ENTER = Neustart   |   M = Menü   |   ESC = Beenden", True, WHITE
            )
            screen.blit(sub, sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 104)))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    play_snake()