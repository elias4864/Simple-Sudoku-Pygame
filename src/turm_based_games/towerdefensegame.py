from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass, field
from enum import Enum, IntEnum
from itertools import chain, cycle
from pathlib import Path
from typing import Callable, List, Optional

import pygame
from pygame.math import Vector2

# ==============================================================================
# KONSTANTEN & LAYOUT
# ==============================================================================
TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 9
HUD_HEIGHT = 64
WIDTH = GRID_COLS * TILE_SIZE           # 1024
PLAY_HEIGHT = GRID_ROWS * TILE_SIZE     # 576
HEIGHT = PLAY_HEIGHT + HUD_HEIGHT       # 640
FPS = 60

GRID_COLOR = (40, 110, 210)
BG_MENU = (25, 30, 45)
BG_GRASS_A = (38, 92, 52)
BG_GRASS_B = (34, 84, 47)
BG_PATH = (128, 108, 82)
BG_PATH_BORDER = (96, 78, 58)
BG_HUD = (22, 26, 38)
COLOR_WHITE = (245, 245, 245)
COLOR_YELLOW = (245, 205, 65)
COLOR_RED = (230, 70, 75)
COLOR_GREEN = (75, 205, 105)
COLOR_CYAN = (90, 215, 245)
COLOR_ORANGE = (245, 145, 50)
COLOR_SELECTED = (238, 121, 66)  # sienna2
COLOR_UNSELECTED = (238, 229, 222)  # seashell2

DEFAULT_PATH: list[tuple[int, int]] = [
    (0, 1), (1, 1), (2, 1), (3, 1), (4, 1),
    (4, 2), (4, 3), (4, 4), (4, 5), (4, 6),
    (5, 6), (6, 6), (7, 6), (8, 6),
    (8, 5), (8, 4), (8, 3), (8, 2),
    (9, 2), (10, 2), (11, 2), (12, 2),
    (12, 3), (12, 4), (12, 5), (12, 6), (12, 7),
    (13, 7), (14, 7), (15, 7),
]

TOWER_TYPES: dict[str, dict] = {
    "1": {
        "name": "Geschütz",
        "cost": 50,
        "range": 145.0,
        "damage": 18,
        "fire_rate": 0.45,
        "bullet_speed": 420.0,
        "color": (75, 165, 245),
        "slow_factor": 1.0,
        "slow_duration": 0.0,
    },
    "2": {
        "name": "Scharfschütze",
        "cost": 90,
        "range": 245.0,
        "damage": 48,
        "fire_rate": 1.15,
        "bullet_speed": 620.0,
        "color": (245, 185, 55),
        "slow_factor": 1.0,
        "slow_duration": 0.0,
    },
    "3": {
        "name": "Frost-Turm",
        "cost": 75,
        "range": 135.0,
        "damage": 12,
        "fire_rate": 0.65,
        "bullet_speed": 360.0,
        "color": (95, 230, 250),
        "slow_factor": 0.48,
        "slow_duration": 2.2,
    },
}

ENEMY_TYPES: dict[str, dict] = {
    "normal": {"hp": 55, "speed": 72.0, "reward": 12, "radius": 15, "color": (220, 75, 75)},
    "fast": {"hp": 35, "speed": 118.0, "reward": 15, "radius": 12, "color": (245, 165, 45)},
    "tank": {"hp": 150, "speed": 46.0, "reward": 28, "radius": 19, "color": (150, 75, 185)},
    "boss": {"hp": 420, "speed": 38.0, "reward": 90, "radius": 24, "color": (180, 25, 45)},
}

MAX_WAVES = 10

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SOUNDS_DIR = PROJECT_ROOT / "assets" / "sounds"


# ==============================================================================
# ZUSTÄNDE & HILFSKLASSEN (KOMPATIBEL ZUM URSPRÜNGLICHEN DESIGN)
# ==============================================================================
class GameState(Enum):
    """Zustände der State Machine für das Tower Game."""

    UNKNOWN = "unknown"
    INITIALIZING = "initializing"
    INITIALIZED = "initialized"
    MAIN_MENU = "main_menu"
    GAME_PLAYING = "game_playing"
    MAP_EDITING = "map_editing"
    GAME_ENDED = "game_ended"
    QUITTING = "quitting"


class StateError(RuntimeError):
    """Wird geworfen, wenn ein unerwarteter GameState vorliegt."""


class Layer(IntEnum):
    BACKGROUND = 0
    PATH = 1
    TOWER = 2
    ENEMY = 3
    PROJECTILE = 4
    UI = 5


class AnimationState(Enum):
    STOPPED = "stopped"
    WALKING = "walking"
    DYING = "dying"
    EXPLODING = "exploding"

    @classmethod
    def state_kills_sprite(cls, state: AnimationState) -> bool:
        return state in (cls.DYING, cls.EXPLODING)


# ==============================================================================
# GRID-, MATH- & PFAD-HELFER
# ==============================================================================
def get_grid_rect(gx: int, gy: int) -> pygame.Rect:
    return pygame.Rect(gx * TILE_SIZE, gy * TILE_SIZE, TILE_SIZE, TILE_SIZE)


def tile_positions() -> list[tuple[int, int]]:
    return [(gx, gy) for gy in range(GRID_ROWS) for gx in range(GRID_COLS)]


def get_tile_position(position: tuple[int, int] | Vector2) -> tuple[int, int]:
    return int(position[0]) // TILE_SIZE, int(position[1]) // TILE_SIZE


def create_tile_map(default_value: int = 0) -> list[list[int]]:
    return [[default_value for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]


def draw_grid(surface: pygame.Surface, color=GRID_COLOR, line_width: int = 1) -> None:
    """Zeichnet das blaue Tile-Raster über die Spielfläche."""
    for gx in range(GRID_COLS + 1):
        x = gx * TILE_SIZE
        pygame.draw.line(surface, color, (x, 0), (x, PLAY_HEIGHT), width=line_width)
    for gy in range(GRID_ROWS + 1):
        y = gy * TILE_SIZE
        pygame.draw.line(surface, color, (0, y), (WIDTH, y), width=line_width)


def extend(iterable, repeat: int):
    return chain.from_iterable(iterable for _ in range(repeat))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def linear(a: float, b: float, m: int, n: int) -> float:
    if n <= 0:
        return b
    return lerp(a, b, m / n)


def interpolate(points: list[tuple[float, float]], steps: int = 10) -> list[tuple[float, float]]:
    if len(points) < 2 or steps <= 0:
        return list(points)
    result: list[tuple[float, float]] = []
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i + 1]
        for s in range(steps):
            result.append((linear(x1, x2, s, steps), linear(y1, y2, s, steps)))
    result.append(points[-1])
    return result


def create_turret_sweep(orientation: float, sweep_degrees: float = 60.0, speed: float = 2.0):
    half = sweep_degrees / 2.0
    steps = max(2, int(sweep_degrees / max(0.5, speed)))
    forward = [orientation - half + (sweep_degrees * i / steps) for i in range(steps + 1)]
    backward = list(reversed(forward[1:-1]))
    return cycle(forward + backward)


def walk_grid(
    tile_map: list[list[int]],
    visited: set[tuple[int, int]],
    gx: int,
    gy: int,
    valid_tile_indices: set[int] | None = None,
) -> list[tuple[int, int]]:
    """Findet einen zusammenhängenden Pfad von (gx, gy) bis zum rechten Spielfeldrand."""
    valid = valid_tile_indices or {1}
    if not (0 <= gx < GRID_COLS and 0 <= gy < GRID_ROWS):
        return []
    if tile_map[gy][gx] not in valid:
        return []

    queue: deque[tuple[tuple[int, int], list[tuple[int, int]]]] = deque([((gx, gy), [(gx, gy)])])
    local_visited = set(visited)
    local_visited.add((gx, gy))

    while queue:
        (cx, cy), path = queue.popleft()
        if cx == GRID_COLS - 1:
            visited.update(local_visited)
            return path
        for dx, dy in ((1, 0), (0, 1), (0, -1), (-1, 0)):
            nx, ny = cx + dx, cy + dy
            if (
                0 <= nx < GRID_COLS
                and 0 <= ny < GRID_ROWS
                and (nx, ny) not in local_visited
                and tile_map[ny][nx] in valid
            ):
                local_visited.add((nx, ny))
                queue.append(((nx, ny), path + [(nx, ny)]))

    return []


def build_path_from_map(tile_map: list[list[int]]) -> list[tuple[int, int]]:
    """Sucht einen gültigen Pfad von der linken Kante zur rechten Kante."""
    for gy in range(GRID_ROWS):
        if tile_map[gy][0] == 1:
            found = walk_grid(tile_map, set(), 0, gy, {1})
            if found:
                return found
    return []


def make_tile_map_from_path(path: list[tuple[int, int]]) -> list[list[int]]:
    tmap = create_tile_map(0)
    for gx, gy in path:
        if 0 <= gx < GRID_COLS and 0 <= gy < GRID_ROWS:
            tmap[gy][gx] = 1
    return tmap


def _load_sound_safe(sound_path: Path) -> Optional[pygame.mixer.Sound]:
    if not sound_path.exists() or pygame.mixer.get_init() is None:
        return None
    try:
        return pygame.mixer.Sound(str(sound_path))
    except pygame.error:
        return None


# ==============================================================================
# UI- & MENÜ-KLASSEN
# ==============================================================================
class Text(pygame.sprite.Sprite):
    """Sprite für Menü- und UI-Texte."""

    def __init__(
        self,
        text: str,
        color=COLOR_UNSELECTED,
        size: int = 32,
        action: Optional[Callable[[], None]] = None,
        font_name: Optional[str] = None,
    ) -> None:
        super().__init__()
        self.text = text
        self.color = color
        self.size = size
        self.action = action
        self.font = pygame.font.Font(font_name, size)
        self.image = pygame.Surface((1, 1), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.render_text()

    def set_text(self, text: str) -> None:
        self.text = text
        self.render_text()

    def render_text(self) -> None:
        center = self.rect.center
        self.image = self.font.render(self.text, True, self.color)
        self.rect = self.image.get_rect(center=center)

    def move(self, position: tuple[int, int], center: bool = True) -> None:
        if center:
            self.rect.center = position
        else:
            self.rect.topleft = position


@dataclass
class MenuGroup:
    render_position: tuple[int, int] = (WIDTH // 2, HEIGHT // 2 - 40)
    selected_color: tuple[int, int, int] = COLOR_SELECTED
    not_selected_color: tuple[int, int, int] = COLOR_UNSELECTED
    selected: int = 0
    items: List[Text] = field(default_factory=list)
    move_sound: Optional[pygame.mixer.Sound] = None
    select_sound: Optional[pygame.mixer.Sound] = None

    def set_selected(self, index: int) -> None:
        if not self.items:
            return
        self.selected = index % len(self.items)
        for i, item in enumerate(self.items):
            item.color = self.selected_color if i == self.selected else self.not_selected_color
            item.render_text()

    def move(self, direction: int, play_sound: bool = True) -> None:
        if not self.items:
            return
        self.set_selected(self.selected + direction)
        if play_sound and self.move_sound is not None:
            self.move_sound.play()

    def forward(self) -> None:
        self.move(1)

    def backward(self) -> None:
        self.move(-1)

    def clear(self) -> None:
        self.items.clear()
        self.selected = 0

    def _layout_items(self) -> None:
        x, y = self.render_position
        for item in self.items:
            item.move((x, y), center=True)
            y += item.rect.height + 16

    def add(self, text: str, size: int = 44, action: Optional[Callable[[], None]] = None) -> None:
        item = Text(text=text, color=self.not_selected_color, size=size, action=action)
        self.items.append(item)
        self._layout_items()
        self.set_selected(self.selected if len(self.items) > 1 else 0)

    def execute(self) -> None:
        if not self.items:
            return
        if self.select_sound is not None:
            self.select_sound.play()
        action = self.items[self.selected].action
        if callable(action):
            action()


@dataclass
class SpriteManager:
    layers: dict = field(default_factory=dict)
    level: Optional[int] = None
    selected: Optional[object] = None

    @classmethod
    def create(cls, layers=None, level=None) -> SpriteManager:
        return cls(layers=layers or {}, level=level, selected=None)

    def move(self, position: tuple[int, int]) -> None:
        if self.selected is not None and hasattr(self.selected, "move"):
            self.selected.move(position, center=False)

    def select_sprites(self, sprites, position=None) -> None:
        self.selected = sprites[0] if sprites else None
        if position is not None:
            self.move(position)

    def place(self, position=None) -> None:
        if position is not None:
            self.move(position)
        self.selected = None

    def kill(self) -> None:
        self.selected = None


# ==============================================================================
# SPIELOBJEKTE: GEGNER, TÜRME, PROJEKTILE
# ==============================================================================
@dataclass
class Enemy:
    kind: str
    path_pixels: list[Vector2]
    max_hp: float
    hp: float
    speed: float
    reward: int
    radius: int
    color: tuple[int, int, int]
    path_index: int = 0
    pos: Vector2 = field(default_factory=lambda: Vector2(0, 0))
    slow_timer: float = 0.0
    slow_factor: float = 1.0
    alive: bool = True
    reached_goal: bool = False

    @classmethod
    def create(cls, kind: str, path_pixels: list[Vector2], wave: int) -> Enemy:
        cfg = ENEMY_TYPES[kind]
        hp_scale = 1.0 + (wave - 1) * 0.16
        hp = cfg["hp"] * hp_scale
        return cls(
            kind=kind,
            path_pixels=path_pixels,
            max_hp=hp,
            hp=hp,
            speed=cfg["speed"],
            reward=cfg["reward"],
            radius=cfg["radius"],
            color=cfg["color"],
            pos=path_pixels[0].copy(),
        )

    def update(self, dt: float) -> None:
        if not self.alive:
            return
        if self.slow_timer > 0:
            self.slow_timer = max(0.0, self.slow_timer - dt)
            if self.slow_timer == 0:
                self.slow_factor = 1.0

        move_dist = self.speed * self.slow_factor * dt
        while move_dist > 0 and self.path_index < len(self.path_pixels) - 1:
            target = self.path_pixels[self.path_index + 1]
            diff = target - self.pos
            dist = diff.length()
            if dist <= move_dist:
                self.pos = target.copy()
                self.path_index += 1
                move_dist -= dist
            else:
                self.pos += diff.normalize() * move_dist
                move_dist = 0

        if self.path_index >= len(self.path_pixels) - 1:
            self.reached_goal = True
            self.alive = False

    def progress(self) -> float:
        if self.path_index >= len(self.path_pixels) - 1:
            return float(len(self.path_pixels))
        nxt = self.path_pixels[self.path_index + 1]
        dist = self.pos.distance_to(nxt)
        return self.path_index + max(0.0, 1.0 - dist / TILE_SIZE)

    def draw(self, surface: pygame.Surface) -> None:
        body_color = COLOR_CYAN if self.slow_timer > 0 else self.color
        cx, cy = int(self.pos.x), int(self.pos.y)
        pygame.draw.circle(surface, body_color, (cx, cy), self.radius)
        pygame.draw.circle(surface, (20, 20, 25), (cx, cy), self.radius, width=2)

        # Lebensbalken
        bar_w = self.radius * 2 + 4
        bar_h = 5
        bx = cx - bar_w // 2
        by = cy - self.radius - 10
        ratio = max(0.0, self.hp / self.max_hp)
        pygame.draw.rect(surface, (45, 45, 55), (bx, by, bar_w, bar_h))
        hp_color = COLOR_GREEN if ratio > 0.5 else (COLOR_YELLOW if ratio > 0.25 else COLOR_RED)
        pygame.draw.rect(surface, hp_color, (bx, by, int(bar_w * ratio), bar_h))


@dataclass
class Projectile:
    pos: Vector2
    target: Enemy
    speed: float
    damage: float
    color: tuple[int, int, int]
    slow_factor: float = 1.0
    slow_duration: float = 0.0
    alive: bool = True

    def update(self, dt: float) -> Optional[Enemy]:
        if not self.alive:
            return None
        if not self.target.alive:
            self.alive = False
            return None

        diff = self.target.pos - self.pos
        dist = diff.length()
        step = self.speed * dt
        if dist <= step + self.target.radius * 0.6:
            self.target.hp -= self.damage
            if self.slow_duration > 0:
                self.target.slow_factor = min(self.target.slow_factor, self.slow_factor)
                self.target.slow_timer = max(self.target.slow_timer, self.slow_duration)
            self.alive = False
            if self.target.hp <= 0:
                self.target.alive = False
                return self.target
            return None

        self.pos += diff.normalize() * step
        return None

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.circle(surface, self.color, (int(self.pos.x), int(self.pos.y)), 5)
        pygame.draw.circle(surface, COLOR_WHITE, (int(self.pos.x), int(self.pos.y)), 2)


@dataclass
class Tower:
    gx: int
    gy: int
    kind: str
    level: int = 1
    cooldown: float = 0.0
    angle: float = 0.0
    total_spent: int = 0

    def __post_init__(self) -> None:
        self.total_spent = TOWER_TYPES[self.kind]["cost"]

    @property
    def center(self) -> Vector2:
        return Vector2(self.gx * TILE_SIZE + TILE_SIZE // 2, self.gy * TILE_SIZE + TILE_SIZE // 2)

    @property
    def cfg(self) -> dict:
        return TOWER_TYPES[self.kind]

    @property
    def attack_range(self) -> float:
        return self.cfg["range"] * (1.0 + (self.level - 1) * 0.14)

    @property
    def damage(self) -> float:
        return self.cfg["damage"] * (1.0 + (self.level - 1) * 0.55)

    @property
    def fire_rate(self) -> float:
        return self.cfg["fire_rate"] * (0.85 ** (self.level - 1))

    @property
    def upgrade_cost(self) -> int:
        return int(self.cfg["cost"] * (0.75 * self.level))

    @property
    def sell_value(self) -> int:
        return int(self.total_spent * 0.7)

    def upgrade(self) -> None:
        self.total_spent += self.upgrade_cost
        self.level += 1

    def update(self, dt: float, enemies: list[Enemy]) -> Optional[Projectile]:
        self.cooldown = max(0.0, self.cooldown - dt)
        rng = self.attack_range
        c = self.center

        best_target: Optional[Enemy] = None
        best_prog = -1.0
        for enemy in enemies:
            if not enemy.alive:
                continue
            if c.distance_to(enemy.pos) <= rng and enemy.progress() > best_prog:
                best_prog = enemy.progress()
                best_target = enemy

        if best_target is None:
            return None

        diff = best_target.pos - c
        self.angle = math.atan2(diff.y, diff.x)
        if self.cooldown <= 0.0:
            self.cooldown = self.fire_rate
            return Projectile(
                pos=c.copy(),
                target=best_target,
                speed=self.cfg["bullet_speed"],
                damage=self.damage,
                color=self.cfg["color"],
                slow_factor=self.cfg["slow_factor"],
                slow_duration=self.cfg["slow_duration"],
            )
        return None

    def draw(self, surface: pygame.Surface, show_range: bool = False) -> None:
        c = self.center
        cx, cy = int(c.x), int(c.y)

        if show_range:
            rng = int(self.attack_range)
            range_surf = pygame.Surface((rng * 2, rng * 2), pygame.SRCALPHA)
            pygame.draw.circle(range_surf, (*self.cfg["color"], 45), (rng, rng), rng)
            pygame.draw.circle(range_surf, (*self.cfg["color"], 160), (rng, rng), rng, width=2)
            surface.blit(range_surf, (cx - rng, cy - rng))

        # Sockel
        base_rect = pygame.Rect(self.gx * TILE_SIZE + 8, self.gy * TILE_SIZE + 8, TILE_SIZE - 16, TILE_SIZE - 16)
        pygame.draw.rect(surface, (48, 54, 68), base_rect, border_radius=8)
        border_col = COLOR_YELLOW if self.level == 3 else (COLOR_CYAN if self.level == 2 else (90, 100, 120))
        pygame.draw.rect(surface, border_col, base_rect, width=2, border_radius=8)

        # Geschützkopf & Lauf
        barrel_len = 24 + (self.level - 1) * 3
        end_x = cx + int(math.cos(self.angle) * barrel_len)
        end_y = cy + int(math.sin(self.angle) * barrel_len)
        pygame.draw.line(surface, (230, 235, 245), (cx, cy), (end_x, end_y), width=7)
        pygame.draw.circle(surface, self.cfg["color"], (cx, cy), 14)
        pygame.draw.circle(surface, (20, 24, 34), (cx, cy), 14, width=2)

        # Level-Sterne / Punkte
        for i in range(self.level):
            px = cx - (self.level - 1) * 5 + i * 10
            py = self.gy * TILE_SIZE + TILE_SIZE - 11
            pygame.draw.circle(surface, COLOR_YELLOW, (px, py), 3)


def generate_wave_queue(wave: int) -> list[str]:
    """Erstellt die Gegnerliste für eine Welle."""
    queue: list[str] = ["normal"] * (4 + wave * 2)
    if wave >= 2:
        queue.extend(["fast"] * (wave - 1))
    if wave >= 3:
        queue.extend(["tank"] * (wave // 2))
    if wave in (5, 8, 10):
        queue.append("boss")
    return queue


# ==============================================================================
# HAUPTKLASSE: TowerGame
# ==============================================================================
@dataclass
class TowerGame:
    screen: Optional[pygame.Surface] = None
    screen_rect: Optional[pygame.Rect] = None
    fullscreen: bool = False
    state: GameState = GameState.UNKNOWN
    clock: pygame.time.Clock = field(default_factory=pygame.time.Clock)
    sprite_manager: SpriteManager = field(default_factory=SpriteManager.create)
    show_grid: bool = True

    # Gameplay-Zustand
    tile_map: list[list[int]] = field(default_factory=lambda: make_tile_map_from_path(DEFAULT_PATH))
    path: list[tuple[int, int]] = field(default_factory=lambda: list(DEFAULT_PATH))
    towers: list[Tower] = field(default_factory=list)
    enemies: list[Enemy] = field(default_factory=list)
    projectiles: list[Projectile] = field(default_factory=list)
    selected_tower_key: str = "1"
    gold: int = 180
    lives: int = 15
    score: int = 0
    kills: int = 0
    wave: int = 0
    wave_queue: list[str] = field(default_factory=list)
    spawn_timer: float = 0.0
    wave_active: bool = False
    paused: bool = False
    speed_mult: int = 1
    muted: bool = False
    victory: bool = False
    status_msg: str = ""
    status_timer: float = 0.0

    # UI / Audio
    main_menu: MenuGroup = field(default_factory=MenuGroup)
    font: Optional[pygame.font.Font] = None
    small_font: Optional[pygame.font.Font] = None
    title_font: Optional[pygame.font.Font] = None
    win_sound: Optional[pygame.mixer.Sound] = None
    gameover_sound: Optional[pygame.mixer.Sound] = None
    end_sound_played: bool = False

    @classmethod
    def create(cls, fullscreen: bool = False) -> TowerGame:
        game = cls(fullscreen=fullscreen, state=GameState.INITIALIZING)
        game.init()
        return game

    def set_state(self, new_state: GameState) -> None:
        self.state = new_state

    def assert_state_is(self, *expected_states: GameState) -> None:
        if self.state not in expected_states:
            raise StateError(f"Expected game state in {expected_states}, got {self.state}")

    def init(self) -> None:
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.init()
        flags = pygame.FULLSCREEN if self.fullscreen else 0
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
        self.screen_rect = self.screen.get_rect()
        pygame.display.set_caption("Tower Defense")

        self.title_font = pygame.font.Font(None, 64)
        self.font = pygame.font.Font(None, 32)
        self.small_font = pygame.font.Font(None, 22)

        self.win_sound = _load_sound_safe(SOUNDS_DIR / "emand_edroff-victory-bell-success-fanfare-576275.mp3")
        self.gameover_sound = _load_sound_safe(SOUNDS_DIR / "universfield-game-over-deep-male-voice-clip-352695.mp3")

        self._build_main_menu()
        self.set_state(GameState.INITIALIZED)

    def _build_main_menu(self) -> None:
        move_snd = _load_sound_safe(SOUNDS_DIR / "menu_move.wav")
        sel_snd = _load_sound_safe(SOUNDS_DIR / "menu_select.wav")
        self.main_menu = MenuGroup(
            render_position=(WIDTH // 2, HEIGHT // 2 - 40),
            move_sound=move_snd,
            select_sound=sel_snd,
        )
        self.main_menu.add("Play", size=52, action=self._start_match)
        self.main_menu.add("Edit Map", size=44, action=lambda: self.set_state(GameState.MAP_EDITING))
        self.main_menu.add("Quit", size=40, action=lambda: self.set_state(GameState.QUITTING))

    def _set_status(self, message: str, duration: float = 2.5) -> None:
        self.status_msg = message
        self.status_timer = duration

    def _path_pixels(self) -> list[Vector2]:
        return [
            Vector2(gx * TILE_SIZE + TILE_SIZE // 2, gy * TILE_SIZE + TILE_SIZE // 2)
            for gx, gy in self.path
        ]

    def _start_match(self) -> None:
        valid_path = build_path_from_map(self.tile_map)
        if not valid_path:
            self.tile_map = make_tile_map_from_path(DEFAULT_PATH)
            valid_path = list(DEFAULT_PATH)
            self._set_status("Ungültige Karte – Standardpfad geladen.")
        self.path = valid_path
        self.towers.clear()
        self.enemies.clear()
        self.projectiles.clear()
        self.gold = 180
        self.lives = 15
        self.score = 0
        self.kills = 0
        self.wave = 0
        self.wave_queue.clear()
        self.wave_active = False
        self.spawn_timer = 0.0
        self.paused = False
        self.speed_mult = 1
        self.victory = False
        self.end_sound_played = False
        self.selected_tower_key = "1"
        self._set_status("Baue Türme & drücke LEERTASTE für Welle 1!", 4.0)
        self.set_state(GameState.GAME_PLAYING)

    def _start_next_wave(self) -> None:
        if self.wave_active or self.wave >= MAX_WAVES:
            return
        self.wave += 1
        self.wave_queue = generate_wave_queue(self.wave)
        self.spawn_timer = 0.1
        self.wave_active = True
        self._set_status(f"Welle {self.wave}/{MAX_WAVES} gestartet!", 2.5)

    def _tower_at(self, gx: int, gy: int) -> Optional[Tower]:
        for tower in self.towers:
            if tower.gx == gx and tower.gy == gy:
                return tower
        return None

    def _handle_play_click(self, pos: tuple[int, int], button: int) -> None:
        x, y = pos
        if y >= PLAY_HEIGHT:
            # Klick in der unteren Toolbar: Turm-Auswahl oder Welle starten
            if 10 <= x <= 145:
                self.selected_tower_key = "1"
            elif 155 <= x <= 315:
                self.selected_tower_key = "2"
            elif 325 <= x <= 475:
                self.selected_tower_key = "3"
            elif WIDTH - 205 <= x <= WIDTH - 15:
                self._start_next_wave()
            return

        gx, gy = get_tile_position(pos)
        if not (0 <= gx < GRID_COLS and 0 <= gy < GRID_ROWS):
            return

        existing = self._tower_at(gx, gy)
        if button == 3:  # Rechtsklick: Verkaufen
            if existing is not None:
                refund = existing.sell_value
                self.gold += refund
                self.towers.remove(existing)
                self._set_status(f"Turm verkauft (+{refund}g).")
            return

        if button != 1:
            return

        if existing is not None:
            if existing.level >= 3:
                self._set_status("Turm ist bereits auf Maximal-Level 3!")
            elif self.gold >= existing.upgrade_cost:
                cost = existing.upgrade_cost
                self.gold -= cost
                existing.upgrade()
                self._set_status(f"Upgrade auf Level {existing.level} (-{cost}g)!")
            else:
                self._set_status(f"Zu wenig Gold für Upgrade ({existing.upgrade_cost}g)!")
            return

        if self.tile_map[gy][gx] == 1:
            self._set_status("Auf dem Weg kann nicht gebaut werden!")
            return

        cfg = TOWER_TYPES[self.selected_tower_key]
        if self.gold < cfg["cost"]:
            self._set_status(f"Zu wenig Gold für {cfg['name']} ({cfg['cost']}g)!")
            return

        self.gold -= cfg["cost"]
        self.towers.append(Tower(gx=gx, gy=gy, kind=self.selected_tower_key))
        self._set_status(f"{cfg['name']} gebaut (-{cfg['cost']}g).")

    def _handle_editor_click(self, pos: tuple[int, int]) -> None:
        if pos[1] >= PLAY_HEIGHT:
            return
        gx, gy = get_tile_position(pos)
        if not (0 <= gx < GRID_COLS and 0 <= gy < GRID_ROWS):
            return
        self.tile_map[gy][gx] = 0 if self.tile_map[gy][gx] == 1 else 1
        found = build_path_from_map(self.tile_map)
        if found:
            self.path = found
            self._set_status(f"Pfad gültig ({len(found)} Felder)!", 1.5)
        else:
            self._set_status("Pfad muss links bis rechts verbinden!", 1.5)

    def _update_playing(self, raw_dt: float) -> None:
        if self.status_timer > 0:
            self.status_timer = max(0.0, self.status_timer - raw_dt)
        if self.paused:
            return

        dt = raw_dt * self.speed_mult

        # Gegner spawnen
        if self.wave_active and self.wave_queue:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                enemy_kind = self.wave_queue.pop(0)
                self.enemies.append(Enemy.create(enemy_kind, self._path_pixels(), self.wave))
                self.spawn_timer = 0.72 if enemy_kind != "boss" else 1.4

        # Gegner bewegen
        for enemy in self.enemies:
            enemy.update(dt)
            if enemy.reached_goal:
                dmg = 5 if enemy.kind == "boss" else 1
                self.lives = max(0, self.lives - dmg)
                self._set_status(f"Gegner durchgekommen! (-{dmg} Leben)", 1.8)

        self.enemies = [e for e in self.enemies if e.alive]

        # Türme schießen
        for tower in self.towers:
            proj = tower.update(dt, self.enemies)
            if proj is not None:
                self.projectiles.append(proj)

        # Projektile bewegen & Treffer auswerten
        for proj in self.projectiles:
            killed = proj.update(dt)
            if killed is not None:
                self.gold += killed.reward
                self.kills += 1
                self.score += killed.reward * 2

        self.projectiles = [p for p in self.projectiles if p.alive]
        self.enemies = [e for e in self.enemies if e.alive]

        # Wellen- & Spielende prüfen
        if self.lives <= 0:
            self.victory = False
            self.set_state(GameState.GAME_ENDED)
            return

        if self.wave_active and not self.wave_queue and not self.enemies:
            self.wave_active = False
            bonus = 35 + self.wave * 10
            self.gold += bonus
            self.score += bonus * 3
            if self.wave >= MAX_WAVES:
                self.victory = True
                self.set_state(GameState.GAME_ENDED)
            else:
                self._set_status(f"Welle {self.wave} geschafft! +{bonus}g Bonus – LEERTASTE für nächste!", 4.5)

    def _draw_map(self, surface: pygame.Surface) -> None:
        for gy in range(GRID_ROWS):
            for gx in range(GRID_COLS):
                rect = get_grid_rect(gx, gy)
                if self.tile_map[gy][gx] == 1:
                    pygame.draw.rect(surface, BG_PATH, rect)
                    pygame.draw.rect(surface, BG_PATH_BORDER, rect, width=2)
                else:
                    grass_col = BG_GRASS_A if (gx + gy) % 2 == 0 else BG_GRASS_B
                    pygame.draw.rect(surface, grass_col, rect)

        if self.show_grid:
            draw_grid(surface, GRID_COLOR, line_width=1)

        if self.path:
            start_rect = get_grid_rect(*self.path[0])
            goal_rect = get_grid_rect(*self.path[-1])
            pygame.draw.rect(surface, COLOR_GREEN, start_rect.inflate(-16, -16), border_radius=6)
            pygame.draw.rect(surface, COLOR_RED, goal_rect.inflate(-16, -16), border_radius=6)
            s_txt = self.small_font.render("S", True, (15, 25, 15))
            g_txt = self.small_font.render("Z", True, COLOR_WHITE)
            surface.blit(s_txt, s_txt.get_rect(center=start_rect.center))
            surface.blit(g_txt, g_txt.get_rect(center=goal_rect.center))

    def _draw_hud(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, BG_HUD, (0, PLAY_HEIGHT, WIDTH, HUD_HEIGHT))
        pygame.draw.line(surface, (70, 85, 115), (0, PLAY_HEIGHT), (WIDTH, PLAY_HEIGHT), width=2)

        # Turm-Buttons links
        btn_specs = [
            ("1", 10, 135),
            ("2", 155, 160),
            ("3", 325, 150),
        ]
        for key, bx, bw in btn_specs:
            cfg = TOWER_TYPES[key]
            selected = key == self.selected_tower_key
            rect = pygame.Rect(bx, PLAY_HEIGHT + 12, bw, 40)
            fill = (55, 70, 100) if selected else (34, 40, 56)
            border = cfg["color"] if selected else (80, 90, 115)
            pygame.draw.rect(surface, fill, rect, border_radius=6)
            pygame.draw.rect(surface, border, rect, width=2, border_radius=6)
            lbl = self.small_font.render(f"[{key}] {cfg['name']} {cfg['cost']}g", True, COLOR_WHITE)
            surface.blit(lbl, lbl.get_rect(center=rect.center))

        # Statuswerte Mitte
        info_txt = self.small_font.render(
            f"Gold: {self.gold}  |  Leben: {self.lives}  |  Welle: {self.wave}/{MAX_WAVES}  |  {self.speed_mult}x",
            True,
            COLOR_YELLOW,
        )
        surface.blit(info_txt, info_txt.get_rect(midleft=(492, PLAY_HEIGHT + 32)))

        # Welle-Button rechts
        w_rect = pygame.Rect(WIDTH - 205, PLAY_HEIGHT + 12, 190, 40)
        can_start = not self.wave_active and self.wave < MAX_WAVES
        w_fill = (35, 125, 65) if can_start else (50, 55, 68)
        pygame.draw.rect(surface, w_fill, w_rect, border_radius=6)
        pygame.draw.rect(surface, COLOR_GREEN if can_start else (90, 95, 110), w_rect, width=2, border_radius=6)
        w_label = f"Welle {self.wave + 1} [Space]" if can_start else "Welle läuft..."
        w_surf = self.small_font.render(w_label, True, COLOR_WHITE)
        surface.blit(w_surf, w_surf.get_rect(center=w_rect.center))

        # Hinweiszeile oben links
        if self.status_msg and self.status_timer > 0:
            msg_surf = self.small_font.render(self.status_msg, True, COLOR_WHITE)
            bg = pygame.Surface((msg_surf.get_width() + 16, msg_surf.get_height() + 8), pygame.SRCALPHA)
            bg.fill((15, 20, 30, 190))
            surface.blit(bg, (10, 8))
            surface.blit(msg_surf, (18, 12))

    def _draw_playing(self, surface: pygame.Surface) -> None:
        self._draw_map(surface)
        mouse_pos = pygame.mouse.get_pos()
        hx, hy = get_tile_position(mouse_pos)
        hovering_tower = self._tower_at(hx, hy) if mouse_pos[1] < PLAY_HEIGHT else None

        for tower in self.towers:
            tower.draw(surface, show_range=(tower is hovering_tower))

        # Bau-Vorschau
        if (
            not self.paused
            and mouse_pos[1] < PLAY_HEIGHT
            and 0 <= hx < GRID_COLS
            and 0 <= hy < GRID_ROWS
            and hovering_tower is None
        ):
            cfg = TOWER_TYPES[self.selected_tower_key]
            valid = self.tile_map[hy][hx] == 0 and self.gold >= cfg["cost"]
            preview_col = COLOR_GREEN if valid else COLOR_RED
            rect = get_grid_rect(hx, hy)
            rng = int(cfg["range"])
            r_surf = pygame.Surface((rng * 2, rng * 2), pygame.SRCALPHA)
            pygame.draw.circle(r_surf, (*preview_col, 38), (rng, rng), rng)
            pygame.draw.circle(r_surf, (*preview_col, 130), (rng, rng), rng, width=1)
            surface.blit(r_surf, (rect.centerx - rng, rect.centery - rng))
            pygame.draw.rect(surface, preview_col, rect.inflate(-8, -8), width=2, border_radius=6)

        for enemy in self.enemies:
            enemy.draw(surface)
        for proj in self.projectiles:
            proj.draw(surface)

        self._draw_hud(surface)

        if self.paused:
            overlay = pygame.Surface((WIDTH, PLAY_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 145))
            surface.blit(overlay, (0, 0))
            p_txt = self.title_font.render("PAUSIERT", True, COLOR_YELLOW)
            h_txt = self.small_font.render("P: Weiter | F: Speed | G: Raster | M: Menü", True, COLOR_WHITE)
            surface.blit(p_txt, p_txt.get_rect(center=(WIDTH // 2, PLAY_HEIGHT // 2 - 20)))
            surface.blit(h_txt, h_txt.get_rect(center=(WIDTH // 2, PLAY_HEIGHT // 2 + 25)))

    def _draw_editor(self, surface: pygame.Surface) -> None:
        self._draw_map(surface)
        pygame.draw.rect(surface, BG_HUD, (0, PLAY_HEIGHT, WIDTH, HUD_HEIGHT))
        valid = bool(build_path_from_map(self.tile_map))
        color = COLOR_GREEN if valid else COLOR_RED
        state_lbl = "Pfad gültig!" if valid else "Pfad unvollständig (links -> rechts)"
        info = self.small_font.render(
            f"EDITOR: Klick = Weg/Gras umschalten | [C] Standard | [Enter] Spielen | [Esc] Menü  —  {state_lbl}",
            True,
            color,
        )
        surface.blit(info, info.get_rect(center=(WIDTH // 2, PLAY_HEIGHT + 32)))

    def _draw_menu(self, surface: pygame.Surface) -> None:
        surface.fill(BG_MENU)
        draw_grid(surface, (36, 48, 72), line_width=1)
        title = self.title_font.render("TOWER DEFENSE", True, COLOR_YELLOW)
        surface.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 140)))

        for item in self.main_menu.items:
            surface.blit(item.image, item.rect)

        hint = self.small_font.render(
            "Pfeile/Maus: Auswählen | Enter: Start | Im Spiel: Linksklick=Bau/Upgrade, Rechtsklick=Verkauf",
            True,
            (185, 195, 215),
        )
        surface.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 36)))

    def _draw_ended(self, surface: pygame.Surface) -> None:
        surface.fill((22, 48, 34) if self.victory else (65, 24, 28))
        title_text = "GEWONNEN!" if self.victory else "GAME OVER"
        title = self.title_font.render(title_text, True, COLOR_GREEN if self.victory else COLOR_RED)
        surface.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 90)))

        stats_txt = self.font.render(
            f"Welle: {self.wave}/{MAX_WAVES}  |  Kills: {self.kills}  |  Score: {self.score}",
            True,
            COLOR_WHITE,
        )
        surface.blit(stats_txt, stats_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 10)))

        hint = self.small_font.render(
            "[R] / Enter: Nochmal spielen   |   [M] / Esc: Hauptmenü",
            True,
            COLOR_YELLOW,
        )
        surface.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 55)))

    def start_game(self) -> None:
        self.assert_state_is(GameState.INITIALIZED, GameState.MAIN_MENU)
        self.set_state(GameState.MAIN_MENU)
        self.loop()

    def loop(self) -> None:
        assert self.screen is not None

        while self.state != GameState.QUITTING:
            raw_dt = min(self.clock.tick(FPS) / 1000.0, 0.05)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.set_state(GameState.QUITTING)
                elif self.state == GameState.MAIN_MENU:
                    if event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_UP, pygame.K_w):
                            self.main_menu.backward()
                        elif event.key in (pygame.K_DOWN, pygame.K_s):
                            self.main_menu.forward()
                        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                            self.main_menu.execute()
                        elif event.key == pygame.K_ESCAPE:
                            self.set_state(GameState.QUITTING)
                    elif event.type == pygame.MOUSEMOTION:
                        for idx, item in enumerate(self.main_menu.items):
                            if item.rect.collidepoint(event.pos):
                                self.main_menu.set_selected(idx)
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        for idx, item in enumerate(self.main_menu.items):
                            if item.rect.collidepoint(event.pos):
                                self.main_menu.set_selected(idx)
                                self.main_menu.execute()
                                break
                elif self.state == GameState.GAME_PLAYING:
                    if event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                            self.selected_tower_key = chr(event.key)
                        elif event.key in (pygame.K_SPACE, pygame.K_n):
                            self._start_next_wave()
                        elif event.key == pygame.K_p:
                            self.paused = not self.paused
                        elif event.key == pygame.K_f:
                            self.speed_mult = 2 if self.speed_mult == 1 else 1
                            self._set_status(f"Spielgeschwindigkeit: {self.speed_mult}x", 1.5)
                        elif event.key == pygame.K_g:
                            self.show_grid = not self.show_grid
                        elif event.key == pygame.K_v:
                            self.muted = not self.muted
                        elif event.key in (pygame.K_m, pygame.K_ESCAPE):
                            self.set_state(GameState.MAIN_MENU)
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        self._handle_play_click(event.pos, event.button)
                elif self.state == GameState.MAP_EDITING:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_c:
                            self.tile_map = make_tile_map_from_path(DEFAULT_PATH)
                            self.path = list(DEFAULT_PATH)
                        elif event.key == pygame.K_RETURN:
                            self._start_match()
                        elif event.key in (pygame.K_m, pygame.K_ESCAPE):
                            self.set_state(GameState.MAIN_MENU)
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        self._handle_editor_click(event.pos)
                elif self.state == GameState.GAME_ENDED:
                    if event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_r, pygame.K_RETURN):
                            self._start_match()
                        elif event.key in (pygame.K_m, pygame.K_ESCAPE):
                            self.set_state(GameState.MAIN_MENU)

            if self.state == GameState.MAIN_MENU:
                self._draw_menu(self.screen)
            elif self.state == GameState.GAME_PLAYING:
                self._update_playing(raw_dt)
                self._draw_playing(self.screen)
            elif self.state == GameState.MAP_EDITING:
                self._draw_editor(self.screen)
            elif self.state == GameState.GAME_ENDED:
                if not self.end_sound_played and not self.muted:
                    snd = self.win_sound if self.victory else self.gameover_sound
                    if snd is not None:
                        snd.play()
                    self.end_sound_played = True
                self._draw_ended(self.screen)

            pygame.display.flip()

        self.quit()

    def quit(self) -> None:
        self.set_state(GameState.QUITTING)
        pygame.quit()


if __name__ == "__main__":
    game = TowerGame.create()
    game.start_game()
