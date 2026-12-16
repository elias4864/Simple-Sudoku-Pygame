from datetime import datetime
import json
from pathlib import Path
import random
from PIL import Image, ImageSequence
import pygame

from black_jack.blackjack import _find_asset, DRAW_IMAGE_PATH

WIDTH = 600
HEIGHT = 400
CELL_SIZE = 20
BASE_FPS = 12
MAX_FPS = 24

BLACK = (18, 18, 18)
WHITE = (255, 255, 255)
GREEN = (70, 200, 90)
DARK_GREEN = (35, 130, 55)
P2_HEAD_COLOR = (255, 190, 60)
P2_TAIL_COLOR = (190, 95, 25)
YELLOW = (240, 200, 60)
ORANGE = (255, 145, 40)
RED = (230, 60, 70)
BORDER_COLOR = (75, 75, 85)
OBSTACLE_COLOR = (120, 125, 140)
GHOST_COLOR = (205, 195, 255)
CYAN = (80, 230, 245)
BLUE = (70, 145, 255)
P3_HEAD_COLOR = (180, 110, 255)
P3_TAIL_COLOR = (105, 45, 175)
ATTACKER_COLOR = (135, 206, 235)
ATTACKER_EYE_COLOR = (255, 240, 120)
LAVA_COLOR = (255, 70, 20)
LAVA_CORE_COLOR = (255, 210, 50)

SHRINK_PER_POINT = 1
SHRINK_PER_TEN_SEC = 2
SHRINK_STEP = CELL_SIZE
MIN_PLAY_WIDTH = 120
MIN_PLAY_HEIGHT = 100
EDGE_PENALTY_COOLDOWN_MS = 1000
POWERUP_LIFETIME_MS = 5500
POWERUP_SPAWN_CHANCE = 0.25

MAX_OBSTACLES = 10
ATTACKER_SPAWN_SCORE = 2
ATTACKER_MOVE_INTERVAL_MS = 60

LAVA_SPAWN_SCORE = 5
LAVA_SPAWN_TIME_MS = 25_000
LAVA_SPREAD_INTERVAL_MS = 2200
MAX_LAVA_CELLS = 22

POWERUP_TYPES = {
    "expand": {"color": BLUE, "label": "EXPAND", "duration_ms": 0},
    "slowmo": {"color": CYAN, "label": "SLOW-MO", "duration_ms": 3000},
    "ghost": {"color": GHOST_COLOR, "label": "GHOST", "duration_ms": 3000},
}

P1_KEYS = {
    pygame.K_w: (0, -CELL_SIZE),
    pygame.K_s: (0, CELL_SIZE),
    pygame.K_a: (-CELL_SIZE, 0),
    pygame.K_d: (CELL_SIZE, 0),
}

P2_KEYS = {
    pygame.K_UP: (0, -CELL_SIZE),
    pygame.K_DOWN: (0, CELL_SIZE),
    pygame.K_LEFT: (-CELL_SIZE, 0),
    pygame.K_RIGHT: (CELL_SIZE, 0),
}

P3_KEYS = {
    pygame.K_i: (0, -CELL_SIZE),
    pygame.K_k: (0, CELL_SIZE),
    pygame.K_j: (-CELL_SIZE, 0),
    pygame.K_l: (CELL_SIZE, 0),
}

SOLO_KEYS = {
    **P1_KEYS,
    **P2_KEYS,
}

BASE_DIR = Path(__file__).resolve().parents[2]
SNAKE_DIR = Path(__file__).resolve().parent
ASSET_DIR = BASE_DIR / "assets"
WELCOME_PATH = ASSET_DIR / "images" / "Welcome.gif"
HIGHSCORE_PATH = SNAKE_DIR / "snake_highscore.json"
LOST_IMAGE_PATH = _find_asset(
    "Lost.jpg",
    ("*lost*.jpg", "*lost*.jpeg", "*lost*.png", "*gameover*.jpg", "*gameover*.png"),
)

WIN_IMAGE_PATH = _find_asset(
    "Win2.jpg",
    ("*win2*.jpg", "*win2*.jpeg", "*win2*.png", "*win*.jpg", "*win*.png"),
)


def format_clock_duration(elapsed_ms: int) -> str:
    total_seconds = max(0, elapsed_ms // 1000)
    minutes, seconds = divmod(total_seconds, 60)
    return f"{minutes:02d}:{seconds:02d}"


def current_real_clock() -> str:
    return datetime.now().strftime("%H:%M:%S")


def find_sound_file(preferred_name: str, patterns: list[str]) -> Path:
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


def find_win_sound() -> Path:
    return _find_asset(
        "emand_edroff-victory-bell-success-fanfare-576275.mp3",
        ("*victory-bell*.mp3", "*victory*.mp3", "*win*.mp3", "*win*.wav"),
    )


WIN_SOUND_PATH = find_win_sound()


def _ensure_mixer() -> bool:
    if pygame.mixer.get_init() is not None:
        return True
    try:
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.mixer.init()
        return pygame.mixer.get_init() is not None
    except pygame.error as err:
        print(f"Warnung: Sound-Mixer konnte nicht initialisiert werden ({err}).")
        return False


def load_sound_asset(path: Path):
    if not path.exists():
        print(f"Hinweis: Keine Sounddatei unter {path} gefunden.")
        return None
    if not _ensure_mixer():
        return None
    try:
        sound = pygame.mixer.Sound(str(path))
        sound.set_volume(1.0)
        print(f"Erfolg: Sound geladen ({path.name})")
        return sound
    except pygame.error as err:
        print(f"Warnung: Sound {path.name} konnte nicht geladen werden ({err}).")
        return path


def play_sound_or_music(sound_obj, path: Path) -> None:
    if not _ensure_mixer():
        return
    if isinstance(sound_obj, pygame.mixer.Sound):
        sound_obj.play()
        return
    target = sound_obj if isinstance(sound_obj, Path) else path
    if target and Path(target).exists():
        try:
            pygame.mixer.music.load(str(target))
            pygame.mixer.music.set_volume(1.0)
            pygame.mixer.music.play()
        except pygame.error as err:
            print(f"Fehler beim Abspielen von {Path(target).name}: {err}")


def load_gif_frames(path: Path | str | None, size: tuple[int, int] | None = None):
    if not path:
        print("Hinweis: Kein Bildpfad für GIF/Game-Over übergeben.")
        return []
    img_path = Path(path)
    if not img_path.exists():
        print(f"Hinweis: Keine Bild-/GIF-Datei unter {img_path} gefunden.")
        return []

    try:
        pil_img = Image.open(img_path)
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

        print(f"Erfolg: Bild/GIF geladen ({img_path.name}, {len(frames)} Frames)")
        return frames
    except Exception as err:
        print(f"Fehler beim Laden von {img_path}: {err}")
        return []


def draw_gif_animation(screen, frames, gif_index: int, gif_timer_ms: int, dt_ms: int, center: tuple[int, int]):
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
    default_scores = {
        "endless_best": 0,
        "classic_best": 0,
        "multiplayer_best": 0,
        "multiplayer3_best": 0,
    }
    if not HIGHSCORE_PATH.exists():
        return default_scores
    try:
        data = json.loads(HIGHSCORE_PATH.read_text(encoding="utf-8"))
        return {
            "endless_best": int(data.get("endless_best", 0)),
            "classic_best": int(data.get("classic_best", data.get("classic_wins", 0))),
            "multiplayer_best": int(data.get("multiplayer_best", 0)),
            "multiplayer3_best": int(data.get("multiplayer3_best", 0)),
        }
    except (OSError, ValueError, TypeError):
        return default_scores


def save_highscores(scores: dict[str, int]) -> None:
    try:
        HIGHSCORE_PATH.write_text(json.dumps(scores, indent=2), encoding="utf-8")
    except OSError as err:
        print(f"Hinweis: Highscore konnte nicht gespeichert werden: {err}")


def get_shrink_steps(score: int, elapsed_ms: int = 0, shrink_reduction: int = 0) -> int:
    time_steps = (max(0, elapsed_ms) // 10_000) * SHRINK_PER_TEN_SEC
    return max(0, score * SHRINK_PER_POINT + time_steps - shrink_reduction)


def get_play_bounds(score: int, elapsed_ms: int = 0, shrink_reduction: int = 0):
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
    left, top, right, bottom = bounds
    pulse = (blink_timer_ms // 200) % 2 == 0

    if not lava_active:
        pygame.draw.rect(screen, BORDER_COLOR, (0, 0, WIDTH, HEIGHT))
        pygame.draw.rect(screen, BLACK, (left, top, right - left, bottom - top))
        return

    screen.fill(LAVA_COLOR)
    pygame.draw.rect(screen, BLACK, (left, top, right - left, bottom - top))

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


def draw_background_grid(screen, bounds):
    left, top, right, bottom = bounds
    for gx in range(left, right, CELL_SIZE):
        for gy in range(top, bottom, CELL_SIZE):
            pygame.draw.rect(screen, (28, 28, 34), (gx, gy, CELL_SIZE, CELL_SIZE), width=1)


def is_pos_near_edge(pos, bounds, margin_cells: int = 2) -> bool:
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


def all_snake_cells(players: list[dict], include_dead: bool = False) -> list[list[int]]:
    cells: list[list[int]] = []
    for p in players:
        if include_dead or p["alive"]:
            cells.extend(p["segments"])
    return cells


def spawn_lava_cells(
    players: list[dict],
    bounds,
    food=None,
    powerup=None,
    obstacles=None,
    attacker_segments=None,
    lava=None,
    count: int = 4,
):
    existing = list(lava or [])
    if len(existing) >= MAX_LAVA_CELLS:
        return existing

    occupied = all_snake_cells(players, include_dead=False) + (obstacles or []) + (attacker_segments or []) + existing
    if food is not None:
        occupied.append(food)
    if powerup is not None:
        occupied.append(powerup["pos"])

    alive_heads = [p["segments"][0] for p in players if p["alive"] and p["segments"]]
    free = get_free_cells(bounds, occupied)
    if alive_heads:
        safe_cells = [
            cell
            for cell in free
            if all(abs(cell[0] - hx) + abs(cell[1] - hy) >= 3 * CELL_SIZE for hx, hy in alive_heads)
        ]
    else:
        safe_cells = free
    pool = safe_cells if safe_cells else free

    added = 0
    while pool and len(existing) < MAX_LAVA_CELLS and added < count:
        chosen = random.choice(pool)
        pool.remove(chosen)
        existing.append(chosen)
        added += 1

    return existing


def draw_lava(screen, lava: list[list[int]], blink_timer_ms: int):
    pulse = (blink_timer_ms // 250) % 2 == 0
    for lx, ly in lava:
        rect = pygame.Rect(lx, ly, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, LAVA_COLOR, rect, border_radius=4)
        inner_pad = 4 if pulse else 6
        inner = pygame.Rect(lx + inner_pad, ly + inner_pad, CELL_SIZE - 2 * inner_pad, CELL_SIZE - 2 * inner_pad)
        pygame.draw.rect(screen, LAVA_CORE_COLOR, inner, border_radius=3)


def draw_obstacles(screen, obstacles: list[list[int]]):
    for ox, oy in obstacles:
        rect = pygame.Rect(ox, oy, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, OBSTACLE_COLOR, rect, border_radius=3)
        pygame.draw.rect(screen, BORDER_COLOR, rect, width=2, border_radius=3)


def create_food(players: list[dict], bounds, obstacles=None, powerup=None, attacker_segments=None, lava=None):
    occupied = all_snake_cells(players, include_dead=False) + (obstacles or []) + (attacker_segments or []) + (lava or [])
    if powerup is not None:
        occupied.append(powerup["pos"])
    free_cells = get_free_cells(bounds, occupied)
    return random.choice(free_cells) if free_cells else None


def create_powerup(players: list[dict], bounds, food, obstacles=None, attacker_segments=None, lava=None):
    occupied = all_snake_cells(players, include_dead=False) + (obstacles or []) + (attacker_segments or []) + (lava or [])
    if food is not None:
        occupied.append(food)
    free_cells = get_free_cells(bounds, occupied)
    if not free_cells:
        return None
    kind = random.choice(list(POWERUP_TYPES.keys()))
    return {"pos": random.choice(free_cells), "kind": kind, "ttl_ms": POWERUP_LIFETIME_MS}


def create_obstacle(players: list[dict], bounds, food, powerup, obstacles, attacker_segments=None, lava=None):
    occupied = all_snake_cells(players, include_dead=False) + obstacles + (attacker_segments or []) + (lava or [])
    if food is not None:
        occupied.append(food)
    if powerup is not None:
        occupied.append(powerup["pos"])

    alive_heads = [p["segments"][0] for p in players if p["alive"] and p["segments"]]
    candidates = [
        cell
        for cell in get_free_cells(bounds, occupied)
        if all(abs(cell[0] - hx) + abs(cell[1] - hy) >= 3 * CELL_SIZE for hx, hy in alive_heads)
    ]
    return random.choice(candidates) if candidates else None


def create_attacker(players: list[dict], bounds, food=None, powerup=None, obstacles=None, lava=None):
    occupied = all_snake_cells(players, include_dead=False) + (obstacles or []) + (lava or [])
    if food is not None:
        occupied.append(food)
    if powerup is not None:
        occupied.append(powerup["pos"])

    alive_heads = [p["segments"][0] for p in players if p["alive"] and p["segments"]]
    candidates = [
        cell
        for cell in get_free_cells(bounds, occupied)
        if all(abs(cell[0] - hx) + abs(cell[1] - hy) >= 4 * CELL_SIZE for hx, hy in alive_heads)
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


def step_attacker(attacker: dict, players: list[dict], bounds, obstacles: list[list[int]], lava=None):
    segments = attacker["segments"]
    if not segments:
        return

    alive_heads = [p["segments"][0] for p in players if p["alive"] and p["segments"]]
    if not alive_heads:
        return

    lava_set = lava or []
    head_x, head_y = segments[0]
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
        nearest_dist = min(abs(nxt[0] - tx) + abs(nxt[1] - ty) for tx, ty in alive_heads)
        valid_moves.append((nearest_dist, (dx, dy), nxt))

    if not valid_moves:
        return

    valid_moves.sort(key=lambda item: item[0])
    if random.random() < 0.9 or len(valid_moves) == 1:
        _, chosen_dir, chosen_pos = valid_moves[0]
    else:
        _, chosen_dir, chosen_pos = random.choice(valid_moves[: min(2, len(valid_moves))])

    attacker["dir"] = chosen_dir
    segments.insert(0, chosen_pos)
    segments.pop()


def draw_attacker(screen, attacker: dict | None):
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


def ensure_food_in_bounds(food, players: list[dict], bounds, obstacles=None, powerup=None, attacker_segments=None, lava=None):
    occupied = all_snake_cells(players, include_dead=False)
    if (
        food is None
        or food in occupied
        or (obstacles and food in obstacles)
        or (attacker_segments and food in attacker_segments)
        or (lava and food in lava)
        or not is_in_bounds(food, bounds)
    ):
        return create_food(players, bounds, obstacles, powerup, attacker_segments, lava)
    return food


def spawn_particles(pos: list[int], color: tuple[int, int, int], count: int = 10):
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


def draw_snake(
    screen,
    snake: list[list[int]],
    direction: tuple[int, int],
    near_edge: bool,
    ghost_active: bool,
    game_over,
    head_color: tuple[int, int, int] = GREEN,
    tail_color: tuple[int, int, int] = DARK_GREEN,
):
    total = max(1, len(snake))
    for idx, segment in enumerate(snake):
        if ghost_active:
            seg_color = WHITE if idx == 0 else GHOST_COLOR
        elif idx == 0 and near_edge and game_over is None:
            seg_color = YELLOW
        else:
            ratio = idx / total
            seg_color = (
                int(head_color[0] * (1 - ratio) + tail_color[0] * ratio),
                int(head_color[1] * (1 - ratio) + tail_color[1] * ratio),
                int(head_color[2] * (1 - ratio) + tail_color[2] * ratio),
            )

        rect = pygame.Rect(segment[0], segment[1], CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, seg_color, rect, border_radius=4 if idx == 0 else 2)

        if idx == 0:
            draw_snake_eyes(screen, rect, direction)


def draw_snake_eyes(screen, head_rect: pygame.Rect, direction: tuple[int, int]):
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
    if len(direction_queue) >= 2:
        return
    last_dir = direction_queue[-1] if direction_queue else current_dir
    if new_dir == last_dir:
        return
    if (new_dir[0] + last_dir[0], new_dir[1] + last_dir[1]) == (0, 0):
        return
    direction_queue.append(new_dir)


def _make_player(
    name: str,
    segments: list[list[int]],
    direction: tuple[int, int],
    head_color: tuple[int, int, int],
    tail_color: tuple[int, int, int],
) -> dict:
    return {
        "name": name,
        "segments": [list(s) for s in segments],
        "direction": direction,
        "direction_queue": [],
        "alive": True,
        "score": 0,
        "shrink_reduction": 0,
        "foods_eaten": 0,
        "slowmo_timer_ms": 0,
        "ghost_timer_ms": 0,
        "near_edge": False,
        "head_color": head_color,
        "tail_color": tail_color,
    }


def reset_game(mode: str = "classic"):
    if mode in ("multiplayer", "multiplayer_3"):
        players = [
            _make_player(
                "Spieler 1",
                [[140, 140], [120, 140], [100, 140]],
                (CELL_SIZE, 0),
                GREEN,
                DARK_GREEN,
            ),
            _make_player(
                "Spieler 2",
                [[460, 140], [480, 140], [500, 140]],
                (-CELL_SIZE, 0),
                P2_HEAD_COLOR,
                P2_TAIL_COLOR,
            ),
        ]
        if mode == "multiplayer_3":
            players.append(
                _make_player(
                    "Spieler 3",
                    [[300, 280], [280, 280], [260, 280]],
                    (CELL_SIZE, 0),
                    P3_HEAD_COLOR,
                    P3_TAIL_COLOR,
                )
            )
    else:
        players = [
            _make_player(
                "Spieler 1",
                [[200, 200], [180, 200], [160, 200]],
                (CELL_SIZE, 0),
                GREEN,
                DARK_GREEN,
            )
        ]

    elapsed_ms = 0
    bounds = get_play_bounds(0, elapsed_ms, 0)
    food = create_food(players, bounds)
    initial_obstacles = []
    for _ in range(2):
        obs = create_obstacle(players, bounds, food, None, initial_obstacles)
        if obs:
            initial_obstacles.append(obs)

    return {
        "mode": mode,
        "players": players,
        "food": food,
        "powerup": None,
        "obstacles": initial_obstacles,
        "attacker": None,
        "lava": [],
        "lava_active": False,
        "lava_spread_timer_ms": 0,
        "particles": [],
        "elapsed_ms": elapsed_ms,
        "blink_timer_ms": 0,
        "paused": False,
        "game_over": None,
        "winner_label": None,
        "is_win": False,
        "end_sound_played": False,
        "gif_index": 0,
        "gif_timer_ms": 0,
    }


def _aggregate_progress(players: list[dict]) -> tuple[int, int, int, bool]:
    total_score = sum(p["score"] for p in players)
    total_shrink_red = sum(p["shrink_reduction"] for p in players)
    any_slowmo = any(p["alive"] and p["slowmo_timer_ms"] > 0 for p in players)
    return total_score, total_shrink_red, len(players), any_slowmo


def _update_highscores_from_state(state: dict, highscores: dict[str, int]) -> None:
    mode = state["mode"]
    best_player_score = max((p["score"] for p in state["players"]), default=0)
    if mode == "classic" and best_player_score > highscores["classic_best"]:
        highscores["classic_best"] = best_player_score
        save_highscores(highscores)
    elif mode == "endless" and best_player_score > highscores["endless_best"]:
        highscores["endless_best"] = best_player_score
        save_highscores(highscores)
    elif mode == "multiplayer" and best_player_score > highscores["multiplayer_best"]:
        highscores["multiplayer_best"] = best_player_score
        save_highscores(highscores)
    elif mode == "multiplayer_3" and best_player_score > highscores["multiplayer3_best"]:
        highscores["multiplayer3_best"] = best_player_score
        save_highscores(highscores)


def _trigger_game_over(state: dict, reason: str, highscores: dict[str, int], gameover_sound, win_sound=None) -> None:
    if state["game_over"] is not None:
        return
    state["game_over"] = reason
    alive_players = [p for p in state["players"] if p["alive"]]
    if len(state["players"]) > 1:
        if len(alive_players) == 1:
            state["winner_label"] = f"Gewinner: {alive_players[0]['name']}"
            state["is_win"] = True
        elif len(alive_players) == 0:
            best_score = max((p["score"] for p in state["players"]), default=0)
            leaders = [p["name"] for p in state["players"] if p["score"] == best_score]
            state["winner_label"] = f"Unentschieden ({', '.join(leaders)})"
    _update_highscores_from_state(state, highscores)
    if not state["end_sound_played"]:
        if state["is_win"] and win_sound is not None:
            play_sound_or_music(win_sound, WIN_SOUND_PATH)
        else:
            play_sound_or_music(gameover_sound, GAMEOVER_SOUND_PATH)
        state["end_sound_played"] = True


def _step_gameplay(state: dict, dt_ms: int, highscores: dict[str, int], gameover_sound, win_sound=None) -> None:
    if state["paused"] or state["game_over"] is not None:
        return

    state["elapsed_ms"] += dt_ms
    state["blink_timer_ms"] += dt_ms

    players = state["players"]
    for p in players:
        if p["alive"]:
            p["slowmo_timer_ms"] = max(0, p["slowmo_timer_ms"] - dt_ms)
            p["ghost_timer_ms"] = max(0, p["ghost_timer_ms"] - dt_ms)

    total_score, total_shrink_red, _, _ = _aggregate_progress(players)

    if not state["lava_active"] and (
        total_score >= LAVA_SPAWN_SCORE or state["elapsed_ms"] >= LAVA_SPAWN_TIME_MS
    ):
        state["lava_active"] = True
        bounds_now = get_play_bounds(total_score, state["elapsed_ms"], total_shrink_red)
        state["lava"] = spawn_lava_cells(
            players,
            bounds_now,
            food=state["food"],
            powerup=state["powerup"],
            obstacles=state["obstacles"],
            attacker_segments=state["attacker"]["segments"] if state["attacker"] else None,
            lava=state["lava"],
            count=4,
        )

    bounds = get_play_bounds(total_score, state["elapsed_ms"], total_shrink_red)

    if state["lava_active"]:
        state["lava_spread_timer_ms"] += dt_ms
        if state["lava_spread_timer_ms"] >= LAVA_SPREAD_INTERVAL_MS:
            state["lava_spread_timer_ms"] = 0
            state["lava"] = spawn_lava_cells(
                players,
                bounds,
                food=state["food"],
                powerup=state["powerup"],
                obstacles=state["obstacles"],
                attacker_segments=state["attacker"]["segments"] if state["attacker"] else None,
                lava=state["lava"],
                count=2,
            )

    if state["attacker"] is None and total_score >= ATTACKER_SPAWN_SCORE:
        state["attacker"] = create_attacker(
            players,
            bounds,
            food=state["food"],
            powerup=state["powerup"],
            obstacles=state["obstacles"],
            lava=state["lava"],
        )

    if state["attacker"] is not None:
        state["attacker"]["move_timer_ms"] += dt_ms
        if state["attacker"]["move_timer_ms"] >= ATTACKER_MOVE_INTERVAL_MS:
            state["attacker"]["move_timer_ms"] = 0
            step_attacker(state["attacker"], players, bounds, state["obstacles"], state["lava"])

    if state["powerup"] is not None:
        state["powerup"]["ttl_ms"] -= dt_ms
        if state["powerup"]["ttl_ms"] <= 0:
            state["powerup"] = None

    attacker_segs = state["attacker"]["segments"] if state["attacker"] else None
    state["food"] = ensure_food_in_bounds(
        state["food"],
        players,
        bounds,
        obstacles=state["obstacles"],
        powerup=state["powerup"],
        attacker_segments=attacker_segs,
        lava=state["lava"],
    )

    alive_players = [p for p in players if p["alive"]]
    if not alive_players:
        _trigger_game_over(state, "Alle Schlangen ausgeschieden", highscores, gameover_sound, win_sound)
        return

    for p in alive_players:
        if not p["alive"] or state["game_over"] is not None:
            continue

        if p["direction_queue"]:
            p["direction"] = p["direction_queue"].pop(0)

        dx, dy = p["direction"]
        head = p["segments"][0]
        new_head = [head[0] + dx, head[1] + dy]

        if not is_in_bounds(new_head, bounds):
            if state["mode"] == "endless":
                left, top, right, bottom = bounds
                wrapped_x = left + ((new_head[0] - left) % max(CELL_SIZE, right - left))
                wrapped_y = top + ((new_head[1] - top) % max(CELL_SIZE, bottom - top))
                new_head = [wrapped_x, wrapped_y]
            else:
                p["alive"] = False
                state["particles"].extend(spawn_particles(head, RED, count=12))
                continue

        if new_head in state["lava"] and p["ghost_timer_ms"] <= 0:
            p["alive"] = False
            state["particles"].extend(spawn_particles(new_head, LAVA_COLOR, count=14))
            continue

        if new_head in state["obstacles"] and p["ghost_timer_ms"] <= 0:
            p["alive"] = False
            state["particles"].extend(spawn_particles(new_head, OBSTACLE_COLOR, count=12))
            continue

        if new_head in p["segments"][:-1] and p["ghost_timer_ms"] <= 0:
            p["alive"] = False
            state["particles"].extend(spawn_particles(new_head, p["head_color"], count=12))
            continue

        other_cells = []
        for other in players:
            if other is not p and other["alive"]:
                other_cells.extend(other["segments"])
        if new_head in other_cells and p["ghost_timer_ms"] <= 0:
            p["alive"] = False
            state["particles"].extend(spawn_particles(new_head, p["head_color"], count=12))
            continue

        if attacker_segs and new_head in attacker_segs and p["ghost_timer_ms"] <= 0:
            p["alive"] = False
            state["particles"].extend(spawn_particles(new_head, ATTACKER_COLOR, count=12))
            continue

        p["segments"].insert(0, new_head)
        ate_food = state["food"] is not None and new_head == state["food"]

        if ate_food:
            p["score"] += 1
            p["foods_eaten"] += 1
            state["particles"].extend(spawn_particles(new_head, RED, count=10))
            state["food"] = create_food(
                players,
                bounds,
                obstacles=state["obstacles"],
                powerup=state["powerup"],
                attacker_segments=attacker_segs,
                lava=state["lava"],
            )

            if state["powerup"] is None and random.random() < POWERUP_SPAWN_CHANCE:
                state["powerup"] = create_powerup(
                    players,
                    bounds,
                    state["food"],
                    obstacles=state["obstacles"],
                    attacker_segments=attacker_segs,
                    lava=state["lava"],
                )

            if len(state["obstacles"]) < MAX_OBSTACLES and p["foods_eaten"] % 2 == 0:
                new_obs = create_obstacle(
                    players,
                    bounds,
                    state["food"],
                    state["powerup"],
                    state["obstacles"],
                    attacker_segments=attacker_segs,
                    lava=state["lava"],
                )
                if new_obs:
                    state["obstacles"].append(new_obs)
        else:
            p["segments"].pop()

        if state["powerup"] is not None and new_head == state["powerup"]["pos"]:
            kind = state["powerup"]["kind"]
            cfg = POWERUP_TYPES[kind]
            state["particles"].extend(spawn_particles(new_head, cfg["color"], count=14))
            if kind == "expand":
                p["shrink_reduction"] += 2
            elif kind == "slowmo":
                p["slowmo_timer_ms"] = cfg["duration_ms"]
            elif kind == "ghost":
                p["ghost_timer_ms"] = cfg["duration_ms"]
            state["powerup"] = None

        p["near_edge"] = is_pos_near_edge(new_head, bounds, margin_cells=2)

    remaining_alive = [p for p in players if p["alive"]]
    if len(players) == 1 and not remaining_alive:
        _trigger_game_over(state, "Kollision / Rand", highscores, gameover_sound, win_sound)
    elif len(players) > 1 and len(remaining_alive) <= 1:
        _trigger_game_over(state, "Runde beendet", highscores, gameover_sound, win_sound)


def draw_menu(
    screen,
    fonts: dict,
    selected_mode: str,
    highscores: dict[str, int],
    welcome_frames: list,
    menu_gif_state: dict,
    dt_ms: int,
):
    screen.fill(BLACK)
    pygame.draw.rect(screen, BORDER_COLOR, (16, 16, WIDTH - 32, HEIGHT - 32), width=3, border_radius=8)

    title = fonts["message"].render("SNAKE - BRUTAL EDITION", True, RED)
    screen.blit(title, title.get_rect(center=(WIDTH // 2, 34)))

    if welcome_frames:
        menu_gif_state["index"], menu_gif_state["timer_ms"] = draw_gif_animation(
            screen,
            welcome_frames,
            menu_gif_state["index"],
            menu_gif_state["timer_ms"],
            dt_ms,
            (WIDTH // 2, 82),
        )
        mode_y = 132
    else:
        mode_y = 88

    c1 = YELLOW if selected_mode == "classic" else WHITE
    c2 = YELLOW if selected_mode == "endless" else WHITE
    c3 = YELLOW if selected_mode == "multiplayer" else WHITE
    c4 = YELLOW if selected_mode == "multiplayer_3" else WHITE

    opt1 = fonts["main"].render(f"[1] Survival-Modus (Best: {highscores['classic_best']})", True, c1)
    opt2 = fonts["main"].render(f"[2] Training-Modus (Best: {highscores['endless_best']})", True, c2)
    opt3 = fonts["main"].render(f"[3] Multiplayer 2 Snakes (Best: {highscores['multiplayer_best']})", True, c3)
    opt4 = fonts["main"].render(f"[4] Multiplayer 3 Snakes (Best: {highscores['multiplayer3_best']})", True, c4)

    screen.blit(opt1, opt1.get_rect(center=(WIDTH // 2, mode_y)))
    screen.blit(opt2, opt2.get_rect(center=(WIDTH // 2, mode_y + 24)))
    screen.blit(opt3, opt3.get_rect(center=(WIDTH // 2, mode_y + 48)))
    screen.blit(opt4, opt4.get_rect(center=(WIDTH // 2, mode_y + 72)))

    info_lines = [
        ("P1: WASD  |  P2: Pfeile  |  P3: IJKL (Multiplayer)", GREEN),
        ("P / SPACE = Pause", YELLOW),
        (f"Rand schrumpft & wird ab {LAVA_SPAWN_SCORE} Pkt / {LAVA_SPAWN_TIME_MS // 1000}s zu LAVA", LAVA_COLOR),
        ("Blau = Expand  |  Cyan = Slow-Mo  |  Weiß = Ghost", GHOST_COLOR),
        (f"Attacker ab {ATTACKER_SPAWN_SCORE} Pkt  |  Uhrzeit: {current_real_clock()}", YELLOW),
        ("ENTER = Starten   |   ESC = Beenden", YELLOW),
    ]
    y = mode_y + 88
    for text, color in info_lines:
        surf = fonts["small"].render(text, True, color)
        screen.blit(surf, surf.get_rect(center=(WIDTH // 2, y)))
        y += 20


def draw_gameplay(screen, fonts: dict, state: dict, bounds, gameover_frames: list, dt_ms: int):
    players = state["players"]
    draw_perimeter_border_or_lava(screen, bounds, state["lava_active"], state["blink_timer_ms"])
    draw_background_grid(screen, bounds)
    draw_lava(screen, state["lava"], state["blink_timer_ms"])
    draw_obstacles(screen, state["obstacles"])

    if state["food"] is not None:
        fx, fy = state["food"]
        pygame.draw.rect(screen, RED, (fx + 2, fy + 2, CELL_SIZE - 4, CELL_SIZE - 4), border_radius=5)

    if state["powerup"] is not None:
        px, py = state["powerup"]["pos"]
        p_cfg = POWERUP_TYPES[state["powerup"]["kind"]]
        pygame.draw.circle(screen, p_cfg["color"], (px + CELL_SIZE // 2, py + CELL_SIZE // 2), CELL_SIZE // 2 - 2)

    draw_attacker(screen, state["attacker"])

    for p in players:
        if p["alive"] and p["segments"]:
            draw_snake(
                screen,
                p["segments"],
                p["direction"],
                p["near_edge"],
                p["ghost_timer_ms"] > 0,
                state["game_over"],
                p["head_color"],
                p["tail_color"],
            )

    state["particles"] = update_and_draw_particles(screen, state["particles"], dt_ms)

    hud_parts = [f"{p['name']}: {p['score']}" for p in players]
    hud_parts.append(f"Zeit: {format_clock_duration(state['elapsed_ms'])}")
    if state["powerup"] is not None:
        hud_parts.append(POWERUP_TYPES[state["powerup"]["kind"]]["label"])
    hud_surf = fonts["small"].render("  |  ".join(hud_parts), True, WHITE)
    screen.blit(hud_surf, (12, 8))

    if state["paused"] and state["game_over"] is None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 145))
        screen.blit(overlay, (0, 0))
        pause_txt = fonts["message"].render("PAUSE", True, YELLOW)
        hint_txt = fonts["small"].render("Drücke P oder SPACE zum Fortsetzen", True, WHITE)
        screen.blit(pause_txt, pause_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 16)))
        screen.blit(hint_txt, hint_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 18)))

    if state["game_over"] is not None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        screen.blit(overlay, (0, 0))

        if gameover_frames:
            state["gif_index"], state["gif_timer_ms"] = draw_gif_animation(
                screen,
                gameover_frames,
                state["gif_index"],
                state["gif_timer_ms"],
                dt_ms,
                (WIDTH // 2, HEIGHT // 2 - 58),
            )
            msg_y = HEIGHT // 2 + 18
        else:
            msg_y = HEIGHT // 2 - 24

        go_surf = fonts["message"].render(f"GAME OVER: {state['game_over']}", True, RED)
        screen.blit(go_surf, go_surf.get_rect(center=(WIDTH // 2, msg_y)))

        if state["winner_label"]:
            win_surf = fonts["main"].render(state["winner_label"], True, YELLOW)
            screen.blit(win_surf, win_surf.get_rect(center=(WIDTH // 2, msg_y + 30)))
            restart_y = msg_y + 58
        else:
            restart_y = msg_y + 32

        restart_surf = fonts["small"].render("ENTER = Neustart   |   M = Menü   |   ESC = Beenden", True, WHITE)
        screen.blit(restart_surf, restart_surf.get_rect(center=(WIDTH // 2, restart_y)))


def play_snake():
    _ensure_mixer()
    pygame.init()
    _ensure_mixer()

    welcome_sound = load_sound_asset(WELCOME_SOUND_PATH)
    gameover_sound = load_sound_asset(GAMEOVER_SOUND_PATH)
    win_sound = load_sound_asset(WIN_SOUND_PATH)
    play_sound_or_music(welcome_sound, WELCOME_SOUND_PATH)

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake Game – Brutal Edition")
    print("Welcome to the Snake Game!")

    welcome_frames = load_gif_frames(WELCOME_PATH, size=(160, 72))
    gameover_frames = load_gif_frames(LOST_IMAGE_PATH, size=(120, 120))
    highscores = load_highscores()

    modes_order = ["classic", "endless", "multiplayer", "multiplayer_3"]
    selected_mode = "classic"
    in_menu = True
    state = reset_game(selected_mode)
    menu_gif_state = {"index": 0, "timer_ms": 0}
    move_accumulator_ms = 0

    clock = pygame.time.Clock()
    fonts = {
        "small": pygame.font.SysFont("arial", 15, bold=True),
        "main": pygame.font.SysFont("arial", 20, bold=True),
        "message": pygame.font.SysFont("arial", 28, bold=True),
    }

    running = True
    while running:
        dt_ms = clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif in_menu:
                    if event.key == pygame.K_1:
                        selected_mode = "classic"
                    elif event.key == pygame.K_2:
                        selected_mode = "endless"
                    elif event.key == pygame.K_3:
                        selected_mode = "multiplayer"
                    elif event.key == pygame.K_4:
                        selected_mode = "multiplayer_3"
                    elif event.key == pygame.K_TAB:
                        idx = modes_order.index(selected_mode)
                        selected_mode = modes_order[(idx + 1) % len(modes_order)]
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        state = reset_game(selected_mode)
                        move_accumulator_ms = 0
                        in_menu = False
                else:
                    if state["game_over"] is not None:
                        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                            state = reset_game(selected_mode)
                            move_accumulator_ms = 0
                        elif event.key == pygame.K_m:
                            in_menu = True
                    else:
                        if event.key in (pygame.K_p, pygame.K_SPACE):
                            state["paused"] = not state["paused"]
                        else:
                            players = state["players"]
                            if len(players) == 1 and event.key in SOLO_KEYS:
                                p1 = players[0]
                                if p1["alive"]:
                                    queue_direction(p1["direction_queue"], p1["direction"], SOLO_KEYS[event.key])
                            else:
                                if len(players) >= 1 and event.key in P1_KEYS:
                                    p1 = players[0]
                                    if p1["alive"]:
                                        queue_direction(p1["direction_queue"], p1["direction"], P1_KEYS[event.key])
                                if len(players) >= 2 and event.key in P2_KEYS:
                                    p2 = players[1]
                                    if p2["alive"]:
                                        queue_direction(p2["direction_queue"], p2["direction"], P2_KEYS[event.key])
                                if len(players) >= 3 and event.key in P3_KEYS:
                                    p3 = players[2]
                                    if p3["alive"]:
                                        queue_direction(p3["direction_queue"], p3["direction"], P3_KEYS[event.key])

        if in_menu:
            draw_menu(
                screen,
                fonts,
                selected_mode,
                highscores,
                welcome_frames,
                menu_gif_state,
                dt_ms,
            )
        else:
            total_score, total_shrink_red, _, any_slowmo = _aggregate_progress(state["players"])
            bounds = get_play_bounds(total_score, state["elapsed_ms"], total_shrink_red)

            if not state["paused"] and state["game_over"] is None:
                speed_fps = min(MAX_FPS, BASE_FPS + total_score // 4)
                if any_slowmo:
                    speed_fps = max(6, speed_fps // 2)
                step_interval_ms = max(40, int(1000 / speed_fps))
                move_accumulator_ms += dt_ms

                while move_accumulator_ms >= step_interval_ms and state["game_over"] is None:
                    move_accumulator_ms -= step_interval_ms
                    _step_gameplay(state, step_interval_ms, highscores, gameover_sound, win_sound)
                    total_score, total_shrink_red, _, _ = _aggregate_progress(state["players"])
                    bounds = get_play_bounds(total_score, state["elapsed_ms"], total_shrink_red)

            draw_gameplay(screen, fonts, state, bounds, gameover_frames, dt_ms)

        pygame.display.flip()

    if _ensure_mixer():
        pygame.mixer.stop()
        pygame.mixer.music.stop()
    pygame.quit()


if __name__ == "__main__":
    play_snake()