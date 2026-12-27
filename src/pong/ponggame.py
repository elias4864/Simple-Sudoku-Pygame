import io
import math
import random
import struct
import wave
from collections import deque
from datetime import datetime
from pathlib import Path
from typing import ClassVar

import pygame

try:
    from PIL import Image, ImageSequence
except ImportError:
    Image = None
    ImageSequence = None

WIDTH, HEIGHT = 900, 600
TOP_BAR_HEIGHT = 44
BOTTOM_BAR_HEIGHT = 36
PLAY_TOP = TOP_BAR_HEIGHT
PLAY_BOTTOM = HEIGHT - BOTTOM_BAR_HEIGHT

TARGET_SCORE = 5
MATCH_TIME_LIMIT_MS = 30_000  # Spiel bricht nach 30 Sekunden ab
FPS = 30
FRAME_TIME_SCALE_BASE = 30.0  # Normiert Bewegung auf 30 FPS

BASE_BALL_SPEED = 4.0
MAX_BALL_SPEED = 10.5
SPEED_INCREMENT = 0.50
FIRE_BOOST_SPEED = 8.8
FIRE_DURATION_MS = 3500
BALL_TRAIL_LENGTH = 20
BUFF_DURATION_MS = 5000

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
CYAN = (0, 200, 255)
YELLOW = (255, 215, 0)
MAGENTA = (255, 90, 210)
GRAY = (60, 60, 70)
GOLD = (255, 215, 0)
ORANGE = (255, 120, 20)
FIRE_RED = (255, 50, 25)

BG_TOP_COLOR = (8, 12, 24)
BG_MID_COLOR = (14, 22, 40)
BG_BOTTOM_COLOR = (18, 28, 48)
GRID_COLOR = (26, 38, 64)
COURT_LINE_COLOR = (52, 74, 114)
ACCENT_GLOW = (0, 180, 235)

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent.parent


def _find_asset(filename: str, patterns: tuple[str, ...]) -> Path:
    search_roots = [
        PROJECT_ROOT / "assets" / "sounds",
        PROJECT_ROOT / "assets" / "images",
        PROJECT_ROOT / "assets",
        BASE_DIR,
        BASE_DIR / "assets",
        BASE_DIR / "sounds",
        BASE_DIR / "audio",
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
    return PROJECT_ROOT / "assets" / "images" / filename


WIN_IMAGE_PATH = _find_asset("Win.jpg", ("*win*.jpg", "*win*.jpeg", "*win*.png"))
LOST_IMAGE_PATH = _find_asset(
    "Lost.jpg",
    ("*lost*.jpg", "*lost*.jpeg", "*lost*.png", "*gameover*.jpg", "*gameover*.png"),
)
BG_IMAGE_PATH = _find_asset(
    "background.jpg",
    ("*background*.jpg", "*background*.png", "*bg*.jpg", "*bg*.png"),
)
WELCOME_PATH = _find_asset(
    "Welcome.gif",
    ("*welcome*.gif", "*welcome*.jpg", "*welcome*.jpeg", "*welcome*.png", "*start*.gif", "*start*.png"),
)
THANKS_GIF_PATH = _find_asset(
    "Thanking.gif",
    ("*thanking*.gif", "*thanking*.jpg", "*thanking*.png"),
)
DRAW_IMAGE_PATH = _find_asset(
    "Draw.gif",
    ("*draw*.gif", "*draw*.jpg", "*draw*.png", "*tie*.gif", "*tie*.jpg", "*tie*.png"),
)

WIN_SOUND_PATH = _find_asset(
    "emand_edroff-victory-bell-success-fanfare-576275.mp3",
    ("*victory-bell*.mp3", "*victory*.mp3", "*win*.mp3"),
)
GAMEOVER_SOUND_PATH = _find_asset(
    "koiroylers-game-over-voice-355993.mp3",
    ("*game-over*.mp3", "*gameover*.mp3", "*game_over*.mp3"),
)
DRAW_SOUND_PATH = _find_asset(
    "freesound_community-draw-sword1-44724.mp3",
    ("*draw-sword*.mp3", "*draw*.mp3", "*sword*.mp3"),
)
CLOCK_CLICK_SOUND_PATH = _find_asset(
    "clock_click.mp3",
    ("*clock*click*.mp3", "*tick*.mp3", "*clock*.mp3", "*clock*click*.wav", "*tick*.wav"),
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


def _ensure_mixer() -> bool:
    if pygame.mixer.get_init() is not None:
        return True
    try:
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.mixer.init()
        return pygame.mixer.get_init() is not None
    except pygame.error as exc:
        print(f"Sound-Mixer konnte nicht initialisiert werden: {exc}")
        return False


def _make_beep_sound(
    freq_hz: float = 520.0, duration_s: float = 0.25, volume: float = 0.35
) -> pygame.mixer.Sound | None:
    if not _ensure_mixer():
        return None
    sample_rate = 44100
    n_samples = int(sample_rate * duration_s)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n_samples):
            t = i / sample_rate
            fade = min(1.0, (n_samples - i) / max(1, int(0.03 * sample_rate)))
            sample = math.sin(2.0 * math.pi * freq_hz * t) * volume * fade
            frames.extend(struct.pack("<h", int(sample * 32767)))
        wav_file.writeframes(frames)
    buf.seek(0)
    try:
        return pygame.mixer.Sound(file=buf)
    except pygame.error:
        return None


def _make_clock_click_sound(volume: float = 0.28) -> pygame.mixer.Sound | None:
    if not _ensure_mixer():
        return None
    sample_rate = 44100
    duration_s = 0.045
    n_samples = int(sample_rate * duration_s)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n_samples):
            t = i / sample_rate
            decay = math.exp(-95.0 * t)
            pulse = math.sin(2.0 * math.pi * 1350.0 * t) * 0.7 + math.sin(2.0 * math.pi * 2700.0 * t) * 0.3
            sample = pulse * decay * volume
            frames.extend(struct.pack("<h", max(-32767, min(32767, int(sample * 32767)))))
        wav_file.writeframes(frames)
    buf.seek(0)
    try:
        return pygame.mixer.Sound(file=buf)
    except pygame.error:
        return None


def _load_sound(path: Path, fallback_freq: float | None = None) -> pygame.mixer.Sound | None:
    if not _ensure_mixer():
        return None
    if not path.exists():
        if fallback_freq is not None:
            return _make_beep_sound(freq_hz=fallback_freq)
        return None
    try:
        return pygame.mixer.Sound(str(path))
    except pygame.error:
        if fallback_freq is not None:
            return _make_beep_sound(freq_hz=fallback_freq)
        return None


def _load_clock_click_sound() -> pygame.mixer.Sound | None:
    if not _ensure_mixer():
        return None
    if CLOCK_CLICK_SOUND_PATH.exists():
        try:
            return pygame.mixer.Sound(str(CLOCK_CLICK_SOUND_PATH))
        except pygame.error:
            pass
    return _make_clock_click_sound()


def _load_welcome_sound(
    path: Path | None = None, fallback_freq: float | None = 587.33
) -> pygame.mixer.Sound | None:
    sound_path = path if (path is not None and path.exists()) else find_welcome_sound()
    return _load_sound(sound_path, fallback_freq=fallback_freq)


def format_clock_duration(elapsed_ms: int) -> str:
    total_seconds = max(0, elapsed_ms // 1000)
    minutes, seconds = divmod(total_seconds, 60)
    return f"{minutes:02d}:{seconds:02d}"


def current_real_clock() -> str:
    return datetime.now().strftime("%H:%M:%S")


def _evaluate_match_outcome(
    scores: list[int], target_score: int, time_expired: bool = False
) -> tuple[str | None, bool]:
    if not scores:
        return None, False

    top_score = max(scores)
    if top_score < target_score and not time_expired:
        return None, False

    leaders = [idx + 1 for idx, score in enumerate(scores) if score == top_score]
    prefix = "Zeit abgelaufen (30s) – " if time_expired else ""

    if len(leaders) > 1:
        names = ", ".join(f"Geek_{i}" for i in leaders)
        return f"{prefix}Unentschieden ({names}) bei {top_score} Punkten!", True

    return f"{prefix}Geek_{leaders[0]} gewinnt!", False


class Striker:
    def __init__(self, posx, posy, width, height, speed, color, player_id: int):
        self.start_x = float(posx)
        self.start_y = float(posy)
        self.posx = float(posx)
        self.posy = float(posy)
        self.width = width
        self.base_height = height
        self.height = height
        self.base_speed = float(speed)
        self.speed = float(speed)
        self.color = color
        self.player_id = player_id
        self.geekRect = pygame.Rect(int(self.posx), int(self.posy), self.width, self.height)
        self.boost_timer_ms = 0
        self.duration_ms = BUFF_DURATION_MS
        self.active_buff: str | None = None
        self.hit_cooldown_ms = 0

    def reset_position(self):
        self.posx = self.start_x
        self.posy = self.start_y
        self.hit_cooldown_ms = 0
        self.geekRect = pygame.Rect(int(self.posx), int(self.posy), self.width, self.height)

    def apply_buff(self, buff_type: str, duration_ms: int = BUFF_DURATION_MS):
        self.reset_buff()
        self.active_buff = buff_type
        self.duration_ms = duration_ms
        self.boost_timer_ms = duration_ms

        if buff_type == "speed":
            self.speed = self.base_speed * 1.45
        elif buff_type == "big":
            center_y = self.posy + self.height / 2.0
            self.height = int(self.base_height * 1.5)
            self.posy = max(
                float(PLAY_TOP),
                min(float(PLAY_BOTTOM - self.height), center_y - self.height / 2.0),
            )
            self.geekRect = pygame.Rect(int(self.posx), int(self.posy), self.width, self.height)

    def reset_buff(self):
        center_y = self.posy + self.height / 2.0
        self.active_buff = None
        self.boost_timer_ms = 0
        self.speed = self.base_speed
        self.height = self.base_height
        self.posy = max(
            float(PLAY_TOP),
            min(float(PLAY_BOTTOM - self.height), center_y - self.height / 2.0),
        )
        self.geekRect = pygame.Rect(int(self.posx), int(self.posy), self.width, self.height)

    def tick_timers(self, dt_ms: int):
        if self.hit_cooldown_ms > 0:
            self.hit_cooldown_ms = max(0, self.hit_cooldown_ms - dt_ms)
        if self.active_buff is not None:
            self.boost_timer_ms -= dt_ms
            if self.boost_timer_ms <= 0:
                self.reset_buff()

    def apply_magnet_pull(self, ball: Ball, frame_scale: float):
        if self.active_buff != "magnet":
            return

        striker_center_x = self.posx + self.width / 2.0
        striker_center_y = self.posy + self.height / 2.0
        dx = striker_center_x - ball.posx
        dy = striker_center_y - ball.posy
        dist = math.hypot(dx, dy)

        if 18.0 < dist < 240.0:
            falloff = 1.0 - dist / 240.0
            pull = 0.035 * falloff * frame_scale
            if self.player_id == 1:
                ball.xFac = max(-1.3, min(1.3, ball.xFac - pull))
            elif self.player_id == 2:
                ball.xFac = max(-1.3, min(1.3, ball.xFac + pull))
            else:
                target_dir = -1.0 if ball.posx > striker_center_x else 1.0
                ball.xFac = max(-1.3, min(1.3, ball.xFac + target_dir * pull * 0.65))

            if abs(dy) > 10.0:
                ball.yFac = max(
                    -1.35,
                    min(1.35, ball.yFac + (0.018 if dy > 0 else -0.018) * falloff * frame_scale),
                )

    def compute_bot_direction(self, ball: Ball) -> float:
        striker_center_y = self.posy + self.height / 2.0
        diff_y = ball.posy - striker_center_y
        if abs(diff_y) < 3.0:
            return 0.0
        return 1.0 if diff_y > 0 else -1.0

    def display(self, screen):
        pygame.draw.rect(screen, self.color, self.geekRect, border_radius=4)
        if self.active_buff is not None:
            border_color = MAGENTA if self.active_buff == "magnet" else YELLOW
            pygame.draw.rect(screen, border_color, self.geekRect, width=2, border_radius=4)

            ratio = max(0.0, min(1.0, self.boost_timer_ms / max(1, self.duration_ms)))
            bar_w = max(18, self.width + 12)
            bar_x = int(self.posx + self.width / 2.0 - bar_w / 2.0)
            bar_y = max(PLAY_TOP + 2, int(self.posy) - 8)
            pygame.draw.rect(screen, GRAY, (bar_x, bar_y, bar_w, 4))
            pygame.draw.rect(screen, border_color, (bar_x, bar_y, int(bar_w * ratio), 4))

    def update(self, yFac: float, frame_scale: float):
        self.posy += self.speed * yFac * frame_scale

        if self.posy <= PLAY_TOP:
            self.posy = float(PLAY_TOP)
        elif self.posy + self.height >= PLAY_BOTTOM:
            self.posy = float(PLAY_BOTTOM - self.height)

        self.geekRect = pygame.Rect(int(self.posx), int(self.posy), self.width, self.height)

    def displayScore(self, screen, font, text, score, x, y, color):
        rendered = font.render(text + str(score), True, color)
        textRect = rendered.get_rect()
        textRect.center = (x, y)
        screen.blit(rendered, textRect)

    def getRect(self):
        return self.geekRect


class Ball:
    def __init__(self, posx, posy, radius, speed, color, trail_length: int = BALL_TRAIL_LENGTH):
        self.posx = float(posx)
        self.posy = float(posy)
        self.radius = radius
        self.base_speed = float(speed)
        self.speed = float(speed)
        self.color = color
        self.trail_color = (120, 220, 255)
        self.xFac = 1.0
        self.yFac = -1.0
        self.scored = False
        self.fire_timer_ms = 0
        self.history: deque[tuple[int, int]] = deque(maxlen=trail_length)

        glow_size = self.radius * 5
        self._glow_surf = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
        center = glow_size // 2
        for r in range(center, 1, -2):
            alpha = int(42 * (1.0 - r / center) ** 1.7)
            pygame.draw.circle(self._glow_surf, (*self.trail_color, alpha), (center, center), r)

    def activate_fireball(self, duration_ms: int = FIRE_DURATION_MS, boost_speed: float = FIRE_BOOST_SPEED):
        self.fire_timer_ms = duration_ms
        self.speed = min(MAX_BALL_SPEED, max(self.speed, boost_speed))

    def tick_timers(self, dt_ms: int):
        if self.fire_timer_ms > 0:
            self.fire_timer_ms = max(0, self.fire_timer_ms - dt_ms)
            if self.fire_timer_ms == 0:
                self.speed = min(MAX_BALL_SPEED, max(self.base_speed, self.speed * 0.85))

    def display(self, screen):
        is_fire = self.fire_timer_ms > 0
        active_trail_col = ORANGE if is_fire else self.trail_color
        core_col = YELLOW if is_fire else self.color
        ring_col = FIRE_RED if is_fire else CYAN

        total = len(self.history)
        for idx, (hx, hy) in enumerate(self.history, start=1):
            factor = idx / max(1, total)
            trail_radius = max(2, int(self.radius * (factor ** 0.75) * (1.1 if is_fire else 0.9)))
            trail_surf = pygame.Surface((trail_radius * 2 + 4, trail_radius * 2 + 4), pygame.SRCALPHA)
            alpha = int((185 if is_fire else 155) * (factor ** 1.4))
            pygame.draw.circle(
                trail_surf,
                (*active_trail_col, alpha),
                (trail_radius + 2, trail_radius + 2),
                trail_radius,
            )
            screen.blit(trail_surf, (hx - trail_radius - 2, hy - trail_radius - 2))

        cx, cy = int(self.posx), int(self.posy)
        if is_fire:
            fire_aura_r = self.radius * 3
            aura_surf = pygame.Surface((fire_aura_r * 2, fire_aura_r * 2), pygame.SRCALPHA)
            pygame.draw.circle(aura_surf, (*ORANGE, 75), (fire_aura_r, fire_aura_r), fire_aura_r)
            screen.blit(aura_surf, aura_surf.get_rect(center=(cx, cy)))
        else:
            glow_rect = self._glow_surf.get_rect(center=(cx, cy))
            screen.blit(self._glow_surf, glow_rect)

        pygame.draw.circle(screen, core_col, (cx, cy), self.radius + (1 if is_fire else 0))
        pygame.draw.circle(screen, ring_col, (cx, cy), self.radius + (1 if is_fire else 0), width=2 if is_fire else 1)
        highlight_offset = max(2, self.radius // 3)
        pygame.draw.circle(
            screen,
            WHITE,
            (cx - highlight_offset, cy - highlight_offset),
            max(2, self.radius // 3),
        )

    def step_motion(self, step_scale: float) -> int:
        self.posx += self.speed * self.xFac * step_scale
        self.posy += self.speed * self.yFac * step_scale

        if self.posy - self.radius <= PLAY_TOP:
            self.posy = float(PLAY_TOP + self.radius)
            self.yFac = abs(self.yFac)
        elif self.posy + self.radius >= PLAY_BOTTOM:
            self.posy = float(PLAY_BOTTOM - self.radius)
            self.yFac = -abs(self.yFac)

        if not self.scored:
            if self.posx <= 0:
                self.scored = True
                return 1
            if self.posx >= WIDTH:
                self.scored = True
                return -1
        return 0

    def record_trail(self):
        self.history.append((int(self.posx), int(self.posy)))

    def reset(self):
        self.posx = float(WIDTH // 2)
        self.posy = float((PLAY_TOP + PLAY_BOTTOM) // 2)
        self.speed = self.base_speed
        self.fire_timer_ms = 0
        self.xFac *= -1.0
        self.yFac = random.choice([-1.0, 1.0]) * random.uniform(0.65, 1.05)
        self.scored = False
        self.history.clear()

    def hit(self, striker: Striker):
        striker.hit_cooldown_ms = 120
        self.speed = min(MAX_BALL_SPEED, self.speed + SPEED_INCREMENT)
        if self.speed >= 7.2 and self.fire_timer_ms == 0 and random.random() < 0.35:
            self.activate_fireball()

        if striker.player_id == 1:
            self.xFac = abs(self.xFac) if self.xFac != 0 else 1.0
            self.posx = striker.posx + striker.width + self.radius + 1.0
        elif striker.player_id == 2:
            self.xFac = -abs(self.xFac) if self.xFac != 0 else -1.0
            self.posx = striker.posx - self.radius - 1.0
        else:
            self.xFac *= -1.0
            if self.xFac > 0:
                self.posx = striker.posx + striker.width + self.radius + 1.0
            else:
                self.posx = striker.posx - self.radius - 1.0

        if striker.height > 0:
            rel_offset = ((self.posy - striker.posy) / striker.height) - 0.5
            self.yFac = max(-1.35, min(1.35, self.yFac + rel_offset * 0.85))
            if abs(self.yFac) < 0.35:
                self.yFac = 0.35 if self.yFac >= 0 else -0.35

    def getRect(self):
        return pygame.Rect(
            int(self.posx - self.radius),
            int(self.posy - self.radius),
            self.radius * 2,
            self.radius * 2,
        )


class PowerUp:
    LABELS: ClassVar = {
        "speed": ("S", YELLOW),
        "big": ("B", YELLOW),
        "magnet": ("M", MAGENTA),
        "slow": ("SL", GOLD),
        "fire": ("F", ORANGE),
    }

    def __init__(self, x: int, y: int, kind: str):
        self.kind = kind
        self.radius = 12
        self.rect = pygame.Rect(x - self.radius, y - self.radius, self.radius * 2, self.radius * 2)

    def display(self, screen, font):
        label, bg_color = self.LABELS.get(self.kind, ("?", YELLOW))
        pygame.draw.circle(screen, bg_color, self.rect.center, self.radius)
        pygame.draw.circle(screen, WHITE, self.rect.center, self.radius, width=1)
        txt = font.render(label, True, BLACK)
        screen.blit(txt, txt.get_rect(center=self.rect.center))


def _round_surface(surf: pygame.Surface, radius: int = 16) -> pygame.Surface:
    w, h = surf.get_size()
    mask = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, w, h), border_radius=radius)
    rounded = pygame.Surface((w, h), pygame.SRCALPHA)
    rounded.blit(surf, (0, 0))
    rounded.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    return rounded


def _load_win_image():
    if not WIN_IMAGE_PATH.exists():
        return None
    try:
        img = pygame.image.load(str(WIN_IMAGE_PATH)).convert_alpha()
        return pygame.transform.scale(img, (400, 300))
    except pygame.error:
        return None


def _load_draw_image():
    if not DRAW_IMAGE_PATH.exists():
        return None
    try:
        img = pygame.image.load(str(DRAW_IMAGE_PATH)).convert_alpha()
        return pygame.transform.scale(img, (400, 300))
    except pygame.error:
        return None


def _load_animated_gif(gif_path: Path, size: tuple[int, int] = (520, 320)) -> list[tuple[pygame.Surface, int]]:
    if not gif_path.exists():
        return []

    if Image is not None and ImageSequence is not None:
        try:
            frames: list[tuple[pygame.Surface, int]] = []
            with Image.open(str(gif_path)) as pil_img:
                base_duration = int(pil_img.info.get("duration", 80))
                for frame in ImageSequence.Iterator(pil_img):
                    rgba = frame.convert("RGBA").resize(size, Image.Resampling.LANCZOS)
                    surf = pygame.image.frombuffer(rgba.tobytes(), rgba.size, "RGBA").convert_alpha()
                    dur_ms = int(frame.info.get("duration", base_duration))
                    frames.append((_round_surface(surf, radius=16), max(20, dur_ms)))
            if frames:
                return frames
        except (OSError, pygame.error, ValueError) as err:
            print(f"Hinweis: GIF konnte nicht geladen werden: {err}")

    try:
        single = pygame.image.load(str(gif_path)).convert_alpha()
        scaled = pygame.transform.smoothscale(single, size)
        return [(_round_surface(scaled, radius=16), 100)]
    except pygame.error:
        return []


def _draw_radial_aura(
    surface: pygame.Surface, center: tuple[int, int], max_r: int, rgb: tuple[int, int, int], max_alpha: int
):
    aura = pygame.Surface((max_r * 2, max_r * 2), pygame.SRCALPHA)
    for r in range(max_r, 4, -4):
        alpha = int(max_alpha * (1.0 - r / max_r) ** 2.0)
        pygame.draw.circle(aura, (*rgb, alpha), (max_r, max_r), r)
    surface.blit(aura, (center[0] - max_r, center[1] - max_r))


def _create_background_surface(width: int, height: int) -> pygame.Surface:
    surf = pygame.Surface((width, height))
    used_image = False

    if BG_IMAGE_PATH.exists():
        try:
            loaded = pygame.image.load(str(BG_IMAGE_PATH)).convert()
            surf.blit(pygame.transform.smoothscale(loaded, (width, height)), (0, 0))
            overlay = pygame.Surface((width, height), pygame.SRCALPHA)
            overlay.fill((8, 12, 24, 145))
            surf.blit(overlay, (0, 0))
            used_image = True
        except pygame.error:
            used_image = False

    if not used_image:
        half_h = height // 2
        for y in range(height):
            if y < half_h:
                t = y / max(1, half_h)
                c1, c2 = BG_TOP_COLOR, BG_MID_COLOR
            else:
                t = (y - half_h) / max(1, height - half_h)
                c1, c2 = BG_MID_COLOR, BG_BOTTOM_COLOR
            r = int(c1[0] + (c2[0] - c1[0]) * t)
            g = int(c1[1] + (c2[1] - c1[1]) * t)
            b = int(c1[2] + (c2[2] - c1[2]) * t)
            pygame.draw.line(surf, (r, g, b), (0, y), (width, y))

        grid_step = 45
        for x in range(grid_step, width, grid_step):
            pygame.draw.line(surf, GRID_COLOR, (x, PLAY_TOP), (x, PLAY_BOTTOM), width=1)
        for y in range(PLAY_TOP + grid_step, PLAY_BOTTOM, grid_step):
            pygame.draw.line(surf, GRID_COLOR, (0, y), (width, y), width=1)

        arena_mid_y = (PLAY_TOP + PLAY_BOTTOM) // 2
        _draw_radial_aura(surf, (width // 2, arena_mid_y), 170, ACCENT_GLOW, 24)
        _draw_radial_aura(surf, (45, arena_mid_y), 110, (0, 210, 90), 18)
        _draw_radial_aura(surf, (width - 45, arena_mid_y), 110, (0, 210, 90), 18)

    center_x = width // 2
    center_y = (PLAY_TOP + PLAY_BOTTOM) // 2

    pygame.draw.circle(surf, COURT_LINE_COLOR, (center_x, center_y), 82, width=2)
    pygame.draw.circle(surf, GRID_COLOR, (center_x, center_y), 77, width=1)
    pygame.draw.circle(surf, COURT_LINE_COLOR, (center_x, center_y), 5)

    for y in range(PLAY_TOP + 10, PLAY_BOTTOM - 8, 22):
        pygame.draw.rect(surf, COURT_LINE_COLOR, (center_x - 2, y, 4, 12), border_radius=2)

    pygame.draw.line(surf, (36, 52, 82), (48, PLAY_TOP + 10), (48, PLAY_BOTTOM - 10), width=1)
    pygame.draw.line(surf, (36, 52, 82), (width - 48, PLAY_TOP + 10), (width - 48, PLAY_BOTTOM - 10), width=1)

    pygame.draw.rect(surf, (7, 10, 18), (0, 0, width, TOP_BAR_HEIGHT))
    pygame.draw.line(surf, COURT_LINE_COLOR, (0, TOP_BAR_HEIGHT), (width, TOP_BAR_HEIGHT), width=2)

    pygame.draw.rect(surf, (7, 10, 18), (0, PLAY_BOTTOM, width, BOTTOM_BAR_HEIGHT))
    pygame.draw.line(surf, COURT_LINE_COLOR, (0, PLAY_BOTTOM), (width, PLAY_BOTTOM), width=2)

    return surf


def _read_player_directions(
    keys,
    geek3_bot_enabled: bool,
    all_bots_enabled: bool,
    geek1: Striker,
    geek2: Striker,
    geek3: Striker,
    ball: Ball,
) -> tuple[float, float, float]:
    if all_bots_enabled:
        d1 = geek1.compute_bot_direction(ball)
        d2 = geek2.compute_bot_direction(ball)
        d3 = geek3.compute_bot_direction(ball)
        return d1, d2, d3

    d1 = (1.0 if keys[pygame.K_s] else 0.0) - (1.0 if keys[pygame.K_w] else 0.0)
    d2 = (1.0 if keys[pygame.K_DOWN] else 0.0) - (1.0 if keys[pygame.K_UP] else 0.0)

    if geek3_bot_enabled:
        d3 = geek3.compute_bot_direction(ball)
    else:
        d3 = (1.0 if keys[pygame.K_k] else 0.0) - (1.0 if keys[pygame.K_i] else 0.0)

    return d1, d2, d3


def play_pong():
    _ensure_mixer()
    pygame.init()
    _ensure_mixer()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Pong - 3 Geeks ")

    font20 = pygame.font.Font("freesansbold.ttf", 20)
    small_font = pygame.font.Font("freesansbold.ttf", 14)
    background_surf = _create_background_surface(WIDTH, HEIGHT)
    win_image = _load_win_image()
    draw_image = _load_draw_image()
    welcome_frames = _load_animated_gif(WELCOME_PATH, size=(520, 320))
    win_sound = _load_sound(WIN_SOUND_PATH, fallback_freq=660.0)
    welcome_sound = _load_welcome_sound(find_welcome_sound(), fallback_freq=587.33)
    gameover_sound = _load_sound(GAMEOVER_SOUND_PATH, fallback_freq=220.0)
    draw_sound = _load_sound(DRAW_SOUND_PATH, fallback_freq=440.0)
    clock_click_sound = _load_clock_click_sound()
    clock = pygame.time.Clock()

    running = True
    in_welcome = True
    welcome_elapsed_ms = 0
    match_elapsed_ms = 0
    clock_click_accum_ms = 0
    gif_frame_idx = 0
    gif_frame_timer_ms = 0
    mid_y = (PLAY_TOP + PLAY_BOTTOM) // 2 - 50

    geek1 = Striker(20, mid_y, 10, 100, 10, GREEN, player_id=1)
    geek2 = Striker(WIDTH - 30, mid_y, 10, 100, 10, GREEN, player_id=2)
    geek3 = Striker(WIDTH // 2 - 5, mid_y, 10, 100, 10, CYAN, player_id=3)
    ball = Ball(
        WIDTH // 2,
        (PLAY_TOP + PLAY_BOTTOM) // 2,
        8,
        BASE_BALL_SPEED,
        WHITE,
        trail_length=BALL_TRAIL_LENGTH,
    )

    geeks_by_id = {1: geek1, 2: geek2, 3: geek3}
    listOfGeeks = [geek1, geek2, geek3]

    geek1Score, geek2Score, geek3Score = 0, 0, 0
    geek3_bot_enabled = False
    all_bots_enabled = False
    lastTouch: int | None = None
    winner_text: str | None = None
    win_sound_played = False
    draw_sound_played = False
    is_draw = False
    is_draw_end = False
    welcome_sound_played = False

    powerup: PowerUp | None = None
    powerup_spawn_timer_ms = 0
    POWERUP_INTERVAL_MS = 7000

    while running:
        dt_ms = clock.tick(100)
        frame_scale = min(2.5, (dt_ms / 1000.0) * FRAME_TIME_SCALE_BASE)
        screen.blit(background_surf, (0, 0))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_TAB:
                    geek3_bot_enabled = not geek3_bot_enabled
                if event.key == pygame.K_b:
                    all_bots_enabled = not all_bots_enabled
                if event.key == pygame.K_f and winner_text is None and not in_welcome:
                    ball.activate_fireball()
                if in_welcome and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    if welcome_sound is not None:
                        welcome_sound.stop()
                    match_elapsed_ms = 0
                    clock_click_accum_ms = 0
                    in_welcome = False
                elif event.key == pygame.K_r and winner_text is not None:
                    if win_sound is not None:
                        win_sound.stop()
                    if gameover_sound is not None:
                        gameover_sound.stop()
                    if draw_sound is not None:
                        draw_sound.stop()
                    geek1Score, geek2Score, geek3Score = 0, 0, 0
                    lastTouch = None
                    winner_text = None
                    win_sound_played = False
                    draw_sound_played = False
                    is_draw = False
                    is_draw_end = False
                    match_elapsed_ms = 0
                    clock_click_accum_ms = 0
                    powerup = None
                    powerup_spawn_timer_ms = 0
                    for g in listOfGeeks:
                        g.reset_buff()
                        g.reset_position()
                    ball.reset()

        if not running:
            break

        if in_welcome:
            if not welcome_sound_played:
                welcome_sound_played = True
                if welcome_sound is not None:
                    welcome_sound.play()

            welcome_elapsed_ms += dt_ms
            fade_alpha = min(255, int((welcome_elapsed_ms / 600.0) * 255))
            bob_y = int(math.sin(welcome_elapsed_ms / 380.0) * 5)

            if welcome_frames:
                gif_frame_timer_ms += dt_ms
                current_surf, current_dur_ms = welcome_frames[gif_frame_idx]
                while gif_frame_timer_ms >= current_dur_ms:
                    gif_frame_timer_ms -= current_dur_ms
                    gif_frame_idx = (gif_frame_idx + 1) % len(welcome_frames)
                    current_surf, current_dur_ms = welcome_frames[gif_frame_idx]

                _draw_radial_aura(screen, (WIDTH // 2, HEIGHT // 2 - 25), 220, ACCENT_GLOW, 32)
                img_rect = current_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 25 + bob_y))

                frame_rect = img_rect.inflate(10, 10)
                frame_surf = pygame.Surface((frame_rect.width, frame_rect.height), pygame.SRCALPHA)
                pygame.draw.rect(
                    frame_surf,
                    (*CYAN, int(180 * (fade_alpha / 255.0))),
                    (0, 0, frame_rect.width, frame_rect.height),
                    width=2,
                    border_radius=20,
                )
                screen.blit(frame_surf, frame_rect)

                img_copy = current_surf.copy()
                img_copy.set_alpha(fade_alpha)
                screen.blit(img_copy, img_rect)
                title_y = img_rect.top - 26
            else:
                title_y = HEIGHT // 2 - 125

            title_surf = font20.render("Pong - 3 Geeks", True, CYAN)
            screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, title_y)))

            bot3_status = "ON" if (geek3_bot_enabled or all_bots_enabled) else "OFF"
            all_bots_status = "ON" if all_bots_enabled else "OFF"
            hint_surf = font20.render(
                f"SPACE / ENTER Start  |  [TAB] Geek3-Bot: {bot3_status}  |  [B] All Bots: {all_bots_status}",
                True,
                WHITE,
            )
            screen.blit(hint_surf, hint_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 168)))

            controls_surf = small_font.render(
                "Steuerung: Geek 1 [W/S]  |  Geek 3 [I/K]  |  Geek 2 [UP/DOWN]  |  [F] Fireball-Speed",
                True,
                YELLOW,
            )
            screen.blit(controls_surf, controls_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 198)))
        elif winner_text is None:
            match_elapsed_ms += dt_ms
            clock_click_accum_ms += dt_ms
            if clock_click_accum_ms >= 1000:
                clock_click_accum_ms -= 1000
                if clock_click_sound is not None:
                    clock_click_sound.play()

            remaining_ms = max(0, MATCH_TIME_LIMIT_MS - match_elapsed_ms)
            time_expired = match_elapsed_ms >= MATCH_TIME_LIMIT_MS

            keys = pygame.key.get_pressed()
            d1, d2, d3 = _read_player_directions(
                keys, geek3_bot_enabled, all_bots_enabled, geek1, geek2, geek3, ball
            )

            ball.tick_timers(dt_ms)
            for g in listOfGeeks:
                g.tick_timers(dt_ms)
                g.apply_magnet_pull(ball, frame_scale)

            if powerup is None:
                powerup_spawn_timer_ms += dt_ms
                if powerup_spawn_timer_ms >= POWERUP_INTERVAL_MS:
                    powerup_spawn_timer_ms = 0
                    px = random.randint(160, WIDTH - 160)
                    py = random.randint(PLAY_TOP + 35, PLAY_BOTTOM - 35)
                    kind = random.choice(["speed", "big", "magnet", "slow", "fire"])
                    powerup = PowerUp(px, py, kind)

            geek1.update(d1, frame_scale)
            geek2.update(d2, frame_scale)
            geek3.update(d3, frame_scale)

            ball.record_trail()
            substeps = 3
            point = 0
            for _ in range(substeps):
                step_res = ball.step_motion(frame_scale / substeps)
                if step_res != 0:
                    point = step_res
                    break

                ball_rect = ball.getRect()
                for idx, g in enumerate(listOfGeeks, start=1):
                    if g.hit_cooldown_ms == 0 and ball_rect.colliderect(g.getRect()):
                        lastTouch = idx
                        ball.hit(g)
                        break

                if powerup is not None and ball_rect.colliderect(powerup.rect):
                    beneficiary_id = lastTouch if lastTouch in geeks_by_id else 1
                    beneficiary = geeks_by_id[beneficiary_id]
                    if powerup.kind in ("speed", "big", "magnet"):
                        beneficiary.apply_buff(powerup.kind)
                    elif powerup.kind == "slow":
                        ball.speed = max(BASE_BALL_SPEED, ball.speed * 0.72)
                    elif powerup.kind == "fire":
                        ball.activate_fireball()
                    powerup = None
                    powerup_spawn_timer_ms = 0

            if point != 0:
                if point == 1:
                    geek2Score += 1
                elif point == -1:
                    geek1Score += 1
                ball.reset()

            winner_text, is_draw = _evaluate_match_outcome(
                [geek1Score, geek2Score, geek3Score],
                TARGET_SCORE,
                time_expired=time_expired,
            )
            is_draw_end = is_draw

            if powerup is not None:
                powerup.display(screen, small_font)
            ball.display(screen)
            for g in listOfGeeks:
                g.display(screen)

            timer_color = FIRE_RED if remaining_ms <= 5000 else YELLOW
            timer_surf = small_font.render(
                f"Restzeit: {format_clock_duration(remaining_ms)} / 00:30",
                True,
                timer_color,
            )
            screen.blit(timer_surf, timer_surf.get_rect(center=(WIDTH // 2, PLAY_BOTTOM + BOTTOM_BAR_HEIGHT // 2)))
        else:
            if is_draw_end:
                if not draw_sound_played and draw_sound is not None:
                    draw_sound_played = True
                    draw_sound.set_volume(1.0)
                    draw_sound.play()

                keys = pygame.key.get_pressed()
                d1, d2, d3 = _read_player_directions(
                    keys, geek3_bot_enabled, all_bots_enabled, geek1, geek2, geek3, ball
                )
                for g in listOfGeeks:
                    g.tick_timers(dt_ms)
                geek1.update(d1, frame_scale)
                geek2.update(d2, frame_scale)
                geek3.update(d3, frame_scale)
            else:
                if not win_sound_played and win_sound is not None:
                    win_sound_played = True
                    win_sound.set_volume(1.0)
                    win_sound.play()

            for g in listOfGeeks:
                g.display(screen)

            end_img = draw_image if is_draw_end else win_image
            if end_img is not None:
                img_rect = end_img.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
                screen.blit(end_img, img_rect)

            banner_surf = font20.render(winner_text, True, YELLOW if is_draw_end else GREEN)
            screen.blit(banner_surf, banner_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 150)))

            restart_surf = small_font.render("[R] Neustart  |  [ESC] Beenden", True, WHITE)
            screen.blit(restart_surf, restart_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 180)))

        if not in_welcome:
            geek1.displayScore(screen, font20, "Geek 1: ", geek1Score, WIDTH // 6, 22, GREEN)
            geek3.displayScore(screen, font20, "Geek 3: ", geek3Score, WIDTH // 2, 22, CYAN)
            geek2.displayScore(screen, font20, "Geek 2: ", geek2Score, (WIDTH * 5) // 6, 22, GREEN)

        pygame.display.flip()

    pygame.quit()



if __name__ == "__main__":
    play_pong()