from collections import deque
import io
import math
from pathlib import Path
import random
import struct
import wave
import pygame

WIDTH, HEIGHT = 900, 600
TARGET_SCORE = 5
FPS = 30

BASE_BALL_SPEED = 4.0
MAX_BALL_SPEED = 9.0
SPEED_INCREMENT = 0.18
BALL_TRAIL_LENGTH = 20
BUFF_DURATION_MS = 5000

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
CYAN = (0, 200, 255)
YELLOW = (255, 215, 0)
MAGENTA = (255, 90, 210)
GRAY = (60, 60, 70)

BG_TOP_COLOR = (10, 14, 24)
BG_BOTTOM_COLOR = (18, 25, 42)
GRID_COLOR = (28, 38, 60)
COURT_LINE_COLOR = (48, 64, 96)

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent.parent  # C:\Users\elias\Sudoku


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
    return PROJECT_ROOT / "assets" / "sounds" / filename


WIN_IMAGE_PATH = _find_asset("Win.jpg", ("*win*.jpg", "*win*.jpeg", "*win*.png"))
LOST_IMAGE_PATH = _find_asset(
    "Lost.jpg",
    ("*lost*.jpg", "*lost*.jpeg", "*lost*.png", "*gameover*.jpg", "*gameover*.png"),
)
BG_IMAGE_PATH = _find_asset(
    "background.jpg",
    ("*background*.jpg", "*background*.png", "*bg*.jpg", "*bg*.png"),
)
WIN_SOUND_PATH = _find_asset(
    "emand_edroff-victory-bell-success-fanfare-576275.mp3",
    ("*victory-bell*.mp3", "*victory*.mp3", "*win*.mp3"),
)
GAMEOVER_SOUND_PATH = _find_asset(
    "koiroylers-game-over-voice-355993.mp3",
    ("*game-over*.mp3", "*gameover*.mp3", "*game_over*.mp3"),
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
    """Erzeugt einen einfachen WAV-Ton im Speicher als Fallback, falls keine Datei gefunden wurde."""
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


def _load_sound(path: Path, fallback_freq: float | None = None) -> pygame.mixer.Sound | None:
    if not _ensure_mixer():
        print(f"Sound-Mixer inaktiv für: {path}")
        return None

    if not path.exists():
        print(f"Sound-Datei nicht gefunden: {path} (PROJECT_ROOT={PROJECT_ROOT})")
        if fallback_freq is not None:
            return _make_beep_sound(freq_hz=fallback_freq)
        return None

    try:
        return pygame.mixer.Sound(str(path))
    except pygame.error as exc:
        print(f"Fehler beim Laden von {path}: {exc}")
        if fallback_freq is not None:
            return _make_beep_sound(freq_hz=fallback_freq)
        return None


class Striker:
    def __init__(self, posx, posy, width, height, speed, color, player_id: int):
        self.posx = posx
        self.posy = posy
        self.width = width
        self.base_height = height
        self.height = height
        self.base_speed = speed
        self.speed = speed
        self.color = color
        self.player_id = player_id
        self.geekRect = pygame.Rect(posx, posy, width, height)
        self.boost_timer_ms = 0
        self.duration_ms = BUFF_DURATION_MS
        self.active_buff: str | None = None

    def apply_buff(self, buff_type: str, duration_ms: int = BUFF_DURATION_MS):
        self.reset_buff()
        self.active_buff = buff_type
        self.duration_ms = duration_ms
        self.boost_timer_ms = duration_ms

        if buff_type == "speed":
            self.speed = self.base_speed * 1.45
        elif buff_type == "big":
            center_y = self.posy + self.height / 2
            self.height = int(self.base_height * 1.5)
            self.posy = max(0, min(HEIGHT - self.height, center_y - self.height / 2))
            self.geekRect = pygame.Rect(self.posx, self.posy, self.width, self.height)

    def reset_buff(self):
        center_y = self.posy + self.height / 2
        self.active_buff = None
        self.boost_timer_ms = 0
        self.speed = self.base_speed
        self.height = self.base_height
        self.posy = max(0, min(HEIGHT - self.height, center_y - self.height / 2))
        self.geekRect = pygame.Rect(self.posx, self.posy, self.width, self.height)

    def tick_buff(self, dt_ms: int):
        if self.active_buff is not None:
            self.boost_timer_ms -= dt_ms
            if self.boost_timer_ms <= 0:
                self.reset_buff()

    def apply_magnet_pull(self, ball: "Ball"):
        if self.active_buff != "magnet":
            return

        striker_center_x = self.posx + self.width / 2
        striker_center_y = self.posy + self.height / 2
        dx = striker_center_x - ball.posx
        dy = striker_center_y - ball.posy
        dist = (dx * dx + dy * dy) ** 0.5

        if 15 < dist < 240:
            pull_strength = 0.045 * (1.0 - dist / 240.0)
            if self.player_id == 1:
                ball.xFac = max(-1.35, min(1.35, ball.xFac - pull_strength))
            elif self.player_id == 2:
                ball.xFac = max(-1.35, min(1.35, ball.xFac + pull_strength))
            else:
                target_dir = -1.0 if ball.posx > striker_center_x else 1.0
                ball.xFac = max(-1.35, min(1.35, ball.xFac + target_dir * pull_strength * 0.6))

            if abs(dy) > 8:
                ball.yFac = max(-1.4, min(1.4, ball.yFac + (0.02 if dy > 0 else -0.02)))

    def display(self, screen):
        pygame.draw.rect(screen, self.color, self.geekRect, border_radius=3)
        if self.active_buff is not None:
            border_color = MAGENTA if self.active_buff == "magnet" else YELLOW
            pygame.draw.rect(screen, border_color, self.geekRect, width=2, border_radius=3)

            ratio = max(0.0, min(1.0, self.boost_timer_ms / max(1, self.duration_ms)))
            bar_w = max(16, self.width + 10)
            bar_x = int(self.posx + self.width / 2 - bar_w / 2)
            bar_y = max(4, int(self.posy) - 8)
            pygame.draw.rect(screen, GRAY, (bar_x, bar_y, bar_w, 4))
            pygame.draw.rect(screen, border_color, (bar_x, bar_y, int(bar_w * ratio), 4))

    def update(self, yFac):
        self.posy += self.speed * yFac

        if self.posy <= 0:
            self.posy = 0
        elif self.posy + self.height >= HEIGHT:
            self.posy = HEIGHT - self.height

        self.geekRect = pygame.Rect(self.posx, self.posy, self.width, self.height)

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
        self.firstTime = 1
        self.history: deque[tuple[int, int]] = deque(maxlen=trail_length)

        glow_size = self.radius * 5
        self._glow_surf = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
        center = glow_size // 2
        for r in range(center, 1, -2):
            alpha = int(38 * (1.0 - r / center) ** 1.7)
            pygame.draw.circle(self._glow_surf, (*self.trail_color, alpha), (center, center), r)

    def display(self, screen):
        total = len(self.history)
        for idx, (hx, hy) in enumerate(self.history, start=1):
            factor = idx / max(1, total)
            trail_radius = max(2, int(self.radius * (factor ** 0.75) * 0.9))
            trail_surf = pygame.Surface((trail_radius * 2 + 4, trail_radius * 2 + 4), pygame.SRCALPHA)
            alpha = int(155 * (factor ** 1.4))
            pygame.draw.circle(
                trail_surf,
                (*self.trail_color, alpha),
                (trail_radius + 2, trail_radius + 2),
                trail_radius,
            )
            screen.blit(trail_surf, (hx - trail_radius - 2, hy - trail_radius - 2))

        cx, cy = int(self.posx), int(self.posy)

        # Weicher Lichtschein um den Ball
        glow_rect = self._glow_surf.get_rect(center=(cx, cy))
        screen.blit(self._glow_surf, glow_rect)

        # Ballkörper + Außenring + Glanzpunkt
        pygame.draw.circle(screen, self.color, (cx, cy), self.radius)
        pygame.draw.circle(screen, CYAN, (cx, cy), self.radius, width=1)
        highlight_offset = max(2, self.radius // 3)
        pygame.draw.circle(
            screen,
            WHITE,
            (cx - highlight_offset, cy - highlight_offset),
            max(2, self.radius // 3),
        )

    def update(self):
        self.history.append((int(self.posx), int(self.posy)))

        self.posx += self.speed * self.xFac
        self.posy += self.speed * self.yFac

        if self.posy - self.radius <= 0:
            self.posy = self.radius
            self.yFac *= -1
        elif self.posy + self.radius >= HEIGHT:
            self.posy = HEIGHT - self.radius
            self.yFac *= -1

        if self.posx <= 0 and self.firstTime:
            self.firstTime = 0
            return 1
        elif self.posx >= WIDTH and self.firstTime:
            self.firstTime = 0
            return -1
        else:
            return 0

    def reset(self):
        self.posx = float(WIDTH // 2)
        self.posy = float(HEIGHT // 2)
        self.speed = self.base_speed
        self.xFac *= -1
        self.yFac = random.choice([-1.0, 1.0]) * random.uniform(0.7, 1.1)
        self.firstTime = 1
        self.history.clear()

    def hit(self, striker: Striker | None = None):
        self.xFac *= -1
        self.speed = min(MAX_BALL_SPEED, self.speed + SPEED_INCREMENT)

        if striker is not None and striker.height > 0:
            if striker.player_id == 1:
                self.posx = striker.posx + striker.width + self.radius + 1
            elif striker.player_id == 2:
                self.posx = striker.posx - self.radius - 1
            else:
                if self.xFac > 0:
                    self.posx = striker.posx + striker.width + self.radius + 1
                else:
                    self.posx = striker.posx - self.radius - 1

            rel_offset = ((self.posy - striker.posy) / striker.height) - 0.5
            self.yFac = max(-1.4, min(1.4, self.yFac + rel_offset * 0.9))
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
    LABELS = {
        "speed": ("S", YELLOW),
        "big": ("B", YELLOW),
        "magnet": ("M", MAGENTA),
    }

    def __init__(self, x: int, y: int, kind: str):
        self.kind = kind
        self.radius = 12
        self.rect = pygame.Rect(x - self.radius, y - self.radius, self.radius * 2, self.radius * 2)

    def display(self, screen, font):
        label, bg_color = self.LABELS.get(self.kind, ("?", YELLOW))
        pygame.draw.circle(screen, bg_color, self.rect.center, self.radius)
        txt = font.render(label, True, BLACK)
        screen.blit(txt, txt.get_rect(center=self.rect.center))


def _load_win_image():
    if not WIN_IMAGE_PATH.exists():
        return None
    try:
        img = pygame.image.load(str(WIN_IMAGE_PATH)).convert_alpha()
        return pygame.transform.scale(img, (400, 300))
    except pygame.error:
        return None


def _create_background_surface(width: int, height: int) -> pygame.Surface:
    """Erstellt einen ruhigen, kontrastreichen Arena-Hintergrund (oder lädt ein optionales Bild)."""
    surf = pygame.Surface((width, height))

    if BG_IMAGE_PATH.exists():
        try:
            loaded = pygame.image.load(str(BG_IMAGE_PATH)).convert()
            surf.blit(pygame.transform.smoothscale(loaded, (width, height)), (0, 0))
            overlay = pygame.Surface((width, height), pygame.SRCALPHA)
            overlay.fill((8, 12, 22, 130))
            surf.blit(overlay, (0, 0))
        except pygame.error:
            pass

    if not BG_IMAGE_PATH.exists() or surf.get_at((0, 0))[:3] == (0, 0, 0):
        # Vertikaler Farbverlauf
        for y in range(height):
            t = y / max(1, height - 1)
            r = int(BG_TOP_COLOR[0] + (BG_BOTTOM_COLOR[0] - BG_TOP_COLOR[0]) * t)
            g = int(BG_TOP_COLOR[1] + (BG_BOTTOM_COLOR[1] - BG_TOP_COLOR[1]) * t)
            b = int(BG_TOP_COLOR[2] + (BG_BOTTOM_COLOR[2] - BG_TOP_COLOR[2]) * t)
            pygame.draw.line(surf, (r, g, b), (0, y), (width, y))

        # Dezentes Arena-Raster
        grid_step = 50
        for x in range(grid_step, width, grid_step):
            pygame.draw.line(surf, GRID_COLOR, (x, 0), (x, height), width=1)
        for y in range(grid_step, height, grid_step):
            pygame.draw.line(surf, GRID_COLOR, (0, y), (width, y), width=1)

        # Feine Hintergrundpunkte für Tiefe
        rng = random.Random(42)
        for _ in range(45):
            sx = rng.randint(12, width - 12)
            sy = rng.randint(42, height - 34)
            pygame.draw.circle(surf, (55, 72, 108), (sx, sy), 1)

    # Oberer Score-Balken & unterer Info-Streifen
    pygame.draw.rect(surf, (8, 11, 20), (0, 0, width, 42))
    pygame.draw.line(surf, COURT_LINE_COLOR, (0, 42), (width, 42), width=2)
    pygame.draw.rect(surf, (8, 11, 20), (0, height - 36, width, 36))
    pygame.draw.line(surf, COURT_LINE_COLOR, (0, height - 36), (width, height - 36), width=2)

    # Mittelkreis & gestrichelte Mittellinie
    center_x, center_y = width // 2, (height + 6) // 2
    pygame.draw.circle(surf, COURT_LINE_COLOR, (center_x, center_y), 78, width=2)
    pygame.draw.circle(surf, GRID_COLOR, (center_x, center_y), 74, width=1)

    for y in range(48, height - 42, 22):
        pygame.draw.rect(surf, COURT_LINE_COLOR, (center_x - 2, y, 4, 12), border_radius=2)

    return surf


def play_pong():
    _ensure_mixer()
    pygame.init()
    _ensure_mixer()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Pong - 3 Geeks")
    print("Welcome to the Pong Game")

    font20 = pygame.font.Font("freesansbold.ttf", 20)
    small_font = pygame.font.Font("freesansbold.ttf", 14)
    background_surf = _create_background_surface(WIDTH, HEIGHT)
    win_image = _load_win_image()
    win_sound = _load_sound(WIN_SOUND_PATH, fallback_freq=660.0)
    gameover_sound = _load_sound(GAMEOVER_SOUND_PATH, fallback_freq=220.0)
    clock = pygame.time.Clock()

    running = True

    geek1 = Striker(20, 0, 10, 100, 10, GREEN, player_id=1)
    geek2 = Striker(WIDTH - 30, 0, 10, 100, 10, GREEN, player_id=2)
    geek3 = Striker(WIDTH // 2 - 5, HEIGHT // 2 - 50, 10, 100, 10, CYAN, player_id=3)
    ball = Ball(WIDTH // 2, HEIGHT // 2, 8, BASE_BALL_SPEED, WHITE, trail_length=BALL_TRAIL_LENGTH)

    geeks_by_id = {1: geek1, 2: geek2, 3: geek3}
    listOfGeeks = [geek1, geek2, geek3]

    geek1Score, geek2Score, geek3Score = 0, 0, 0
    geek1YFac, geek2YFac, geek3YFac = 0, 0, 0
    lastTouch = None
    winner_text = None
    win_sound_played = False

    powerup: PowerUp | None = None
    powerup_spawn_timer_ms = 0
    POWERUP_INTERVAL_MS = 7000

    while running:
        dt_ms = clock.tick(FPS)
        screen.blit(background_surf, (0, 0))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_UP:
                    geek2YFac = -1
                if event.key == pygame.K_DOWN:
                    geek2YFac = 1
                if event.key == pygame.K_w:
                    geek1YFac = -1
                if event.key == pygame.K_s:
                    geek1YFac = 1
                if event.key == pygame.K_i:
                    geek3YFac = -1
                if event.key == pygame.K_k:
                    geek3YFac = 1

                if event.key == pygame.K_r and winner_text is not None:
                    if win_sound is not None:
                        win_sound.stop()
                    if gameover_sound is not None:
                        gameover_sound.stop()
                    geek1Score, geek2Score, geek3Score = 0, 0, 0
                    lastTouch = None
                    winner_text = None
                    win_sound_played = False
                    powerup = None
                    powerup_spawn_timer_ms = 0
                    for g in listOfGeeks:
                        g.reset_buff()
                    ball.reset()

            if event.type == pygame.KEYUP:
                if event.key in (pygame.K_UP, pygame.K_DOWN):
                    geek2YFac = 0
                if event.key in (pygame.K_w, pygame.K_s):
                    geek1YFac = 0
                if event.key in (pygame.K_i, pygame.K_k):
                    geek3YFac = 0

        if not running:
            break

        if winner_text is None:
            for g in listOfGeeks:
                g.tick_buff(dt_ms)
                g.apply_magnet_pull(ball)

            if powerup is None:
                powerup_spawn_timer_ms += dt_ms
                if powerup_spawn_timer_ms >= POWERUP_INTERVAL_MS:
                    powerup_spawn_timer_ms = 0
                    px = random.randint(160, WIDTH - 160)
                    py = random.randint(80, HEIGHT - 80)
                    kind = random.choice(["speed", "big", "magnet"])
                    powerup = PowerUp(px, py, kind)

            for idx, geek in enumerate(listOfGeeks, start=1):
                if ball.getRect().colliderect(geek.getRect()):
                    ball.hit(geek)
                    lastTouch = idx

            if powerup is not None and ball.getRect().colliderect(powerup.rect):
                if lastTouch in geeks_by_id:
                    geeks_by_id[lastTouch].apply_buff(powerup.kind, duration_ms=BUFF_DURATION_MS)
                powerup = None

            geek1.update(geek1YFac)
            geek2.update(geek2YFac)
            geek3.update(geek3YFac)
            point = ball.update()

            if point == -1:
                geek1Score += 1
                if lastTouch == 3:
                    geek3Score += 1
            elif point == 1:
                geek2Score += 1
                if lastTouch == 3:
                    geek3Score += 1

            if point:
                ball.reset()
                lastTouch = None

            if geek1Score >= TARGET_SCORE:
                winner_text = "Geek_1 gewinnt!"
            elif geek2Score >= TARGET_SCORE:
                winner_text = "Geek_2 gewinnt!"
            elif geek3Score >= TARGET_SCORE:
                winner_text = "Geek_3 gewinnt!"

            if winner_text is not None and not win_sound_played:
                win_sound_played = True
                if win_sound is not None:
                    win_sound.play()

            if powerup is not None:
                powerup.display(screen, small_font)

            geek1.display(screen)
            geek2.display(screen)
            geek3.display(screen)
            ball.display(screen)

            info_txt = small_font.render(
                f"Ball: {ball.speed:.1f}  |  Power-Ups: [S] Speed, [B] Groß, [M] Magnet",
                True,
                WHITE,
            )
            screen.blit(info_txt, (WIDTH // 2 - info_txt.get_width() // 2, HEIGHT - 24))
        else:
            if win_image is not None:
                img_rect = win_image.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
                screen.blit(win_image, img_rect)

            label = font20.render(winner_text + " - R zum Neustart", True, WHITE)
            label_rect = label.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 160))
            screen.blit(label, label_rect)

        geek1.displayScore(screen, font20, "Geek_1 : ", geek1Score, 210, 21, WHITE)
        geek3.displayScore(screen, font20, "Geek_3 : ", geek3Score, WIDTH // 2, 21, CYAN)
        geek2.displayScore(screen, font20, "Geek_2 : ", geek2Score, WIDTH - 110, 21, WHITE)

        pygame.display.update()

    pygame.mixer.quit()
    pygame.quit()
    print("Thanks for Playing the Pong Game!")


if __name__ == "__main__":
    play_pong()