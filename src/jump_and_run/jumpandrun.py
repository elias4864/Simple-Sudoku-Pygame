import io
import math
import struct
import sys
from pathlib import Path
import pygame

WIDTH, HEIGHT = 900, 500
screen: pygame.Surface
clock: pygame.time.Clock
font: pygame.font.Font
small_font: pygame.font.Font

# Paths
MODULE_DIR = Path(__file__).resolve().parent
BASE_DIR = MODULE_DIR
ASSET_DIR = MODULE_DIR / "assets"
IMAGES_DIR = ASSET_DIR / "images"
SOUNDS_DIR = ASSET_DIR / "sounds"

# Colors
SKY = (135, 206, 235)
GREEN = (50, 180, 80)
DARK_GREEN = (30, 120, 50)
BLUE = (40, 90, 220)
YELLOW = (255, 220, 0)
LAVA_RED = (235, 65, 20)
LAVA_ORANGE = (255, 150, 25)
BLACK = (20, 20, 20)
WHITE = (255, 255, 255)


def _find_asset(filename: str, patterns: tuple[str, ...], default_dir: Path | None = None) -> Path:
    search_roots = [
        IMAGES_DIR,
        SOUNDS_DIR,
        ASSET_DIR,
        MODULE_DIR,
        BASE_DIR,
        BASE_DIR.parent,
        BASE_DIR.parent.parent,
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

    fallback_root = default_dir if default_dir is not None else IMAGES_DIR
    return fallback_root / filename


def _find_first_existing(candidates: list[Path]) -> Path | None:
    for path in candidates:
        if path is not None and path.exists():
            return path
    return None


WIN_IMAGE_PATH = _find_first_existing([
    _find_asset("Win.jpg", ("*win*.jpg", "*win*.jpeg", "*win*.png"), IMAGES_DIR),
    _find_asset("Win2.gif", ("*win2*.gif", "*win*.gif"), IMAGES_DIR),
])

LOST_IMAGE_PATH = _find_first_existing([
    _find_asset("Lost.jpg", ("*lost*.jpg", "*lost*.jpeg", "*lost*.png"), IMAGES_DIR),
    _find_asset("Game Over.gif", ("*game over*.gif", "*gameover*.gif", "*gameover*.jpg", "*gameover*.png"), IMAGES_DIR),
])

PLAYING_IMAGE_PATH = _find_first_existing([
    _find_asset("Playing.webp", ("*playing*.webp", "*playing*.jpg", "*playing*.png", "*bg*.webp", "*bg*.jpg"), IMAGES_DIR),
])

THANKS_IMAGE_PATH = _find_first_existing([
    _find_asset("Thanks.gif", ("*thanks*.gif",), IMAGES_DIR),
    _find_asset("Thanks.jpg", ("*thanks*.jpg", "*thanks*.jpeg", "*thanks*.png"), IMAGES_DIR),
])

DRAW_IMAGE_PATH = _find_first_existing([
    _find_asset("Draw.gif", ("*draw*.gif", "*draw*.jpg", "*draw*.png", "*tie*.gif", "*tie*.jpg", "*tie*.png"), IMAGES_DIR),
])

WELCOME_PATH = _find_first_existing([
    _find_asset("Welcome.gif", ("*welcome*.gif", "*welcome*.jpg", "*welcome*.jpeg", "*welcome*.png", "*start*.gif", "*start*.png"), IMAGES_DIR),
])


def find_win_sound() -> Path:
    return _find_asset(
        "emand_edroff-victory-bell-success-fanfare-576275.mp3",
        ("*victory-bell*.mp3", "*victory*.mp3", "*win*.mp3", "*win*.wav"),
        default_dir=SOUNDS_DIR,
    )


def find_gameover_sound() -> Path:
    return _find_asset(
        "koiroylers-game-over-voice-355993.mp3",
        ("*game-over*.mp3", "*gameover*.mp3", "*game_over*.mp3", "*gameover*.wav"),
        default_dir=SOUNDS_DIR,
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
        default_dir=SOUNDS_DIR,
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
        default_dir=SOUNDS_DIR,
    )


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


def _make_fallback_surface(width: int, height: int, bg_color=DARK_GREEN, label: str = "") -> pygame.Surface:
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    surf.fill(bg_color)
    pygame.draw.rect(surf, WHITE, surf.get_rect(), width=2, border_radius=8)
    if label:
        txt = small_font.render(label, True, WHITE)
        rect = txt.get_rect(center=(width // 2, height // 2))
        surf.blit(txt, rect)
    return surf


def load_image_safely(
    path: Path | None,
    scale_size=None,
    convert_alpha: bool = True,
    fallback_surface: pygame.Surface | None = None,
):
    if path is None or not path.exists():
        print(f"Hinweis: Bild nicht gefunden unter {path} – nutze Fallback.")
        return fallback_surface

    try:
        image = pygame.image.load(str(path))
        image = image.convert_alpha() if convert_alpha else image.convert()
        if scale_size is not None:
            image = pygame.transform.scale(image, scale_size)
        print(f"Erfolg: Bild geladen -> {path} ({image.get_width()}x{image.get_height()} px)")
        return image
    except pygame.error as err:
        print(f"Fehler beim Laden des Bildes {path}: {err} – nutze Fallback.")
        return fallback_surface


def _load_gif_frames(
    image_path: Path | None,
    width: int,
    height: int,
    fallback_surface: pygame.Surface | None = None,
) -> list[tuple[pygame.Surface, int]] | None:
    if image_path is None or not image_path.exists():
        print(f"Hinweis: GIF-Datei nicht gefunden unter {image_path} – nutze Fallback.")
        return [(fallback_surface, 120)] if fallback_surface is not None else None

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
                    scaled = pygame.transform.smoothscale(surface=surf, size=(width, height))
                    frames.append((scaled, duration))
            if frames:
                print(f"Erfolg: GIF geladen ({len(frames)} Frames) -> {image_path}")
                return frames
        except ImportError:
            print("Hinweis: Pillow (PIL) nicht installiert – nutze Bild-Fallback.")
        except Exception as err:
            print(f"Fehler beim Laden des GIFs {image_path}: {err} – nutze Bild-Fallback.")

    img = load_image_safely(image_path, scale_size=(width, height), convert_alpha=True, fallback_surface=fallback_surface)
    return [(img, 100)] if img is not None else None


def _make_fallback_beep(freq: float = 520.0, duration_ms: int = 160) -> pygame.mixer.Sound | None:
    if not _ensure_mixer():
        return None
    sample_rate = 22050
    n_samples = max(1, int(sample_rate * duration_ms / 1000))
    buf = io.BytesIO()
    data_size = n_samples * 2
    buf.write(b"RIFF")
    buf.write(struct.pack("<I", 36 + data_size))
    buf.write(b"WAVEfmt ")
    buf.write(struct.pack("<IHHIIHH", 16, 1, 1, sample_rate, sample_rate * 2, 2, 16))
    buf.write(b"data")
    buf.write(struct.pack("<I", data_size))
    for i in range(n_samples):
        envelope = 1.0 - (i / n_samples)
        val = int(2500 * envelope * math.sin(2.0 * math.pi * freq * i / sample_rate))
        buf.write(struct.pack("<h", max(-32767, min(32767, val))))
    buf.seek(0)
    try:
        return pygame.mixer.Sound(file=buf)
    except pygame.error:
        return None


def _load_sound_safely(path: Path | None, label: str = "", fallback_freq: float = 520.0):
    if path is None or not path.exists():
        print(f"Hinweis: Sound ({label}) nicht gefunden unter {path} – nutze Beep-Fallback.")
        return _make_fallback_beep(freq=fallback_freq)
    if not _ensure_mixer():
        return None
    try:
        sound = pygame.mixer.Sound(str(path))
        print(f"Erfolg: Sound ({label}) geladen -> {path}")
        return sound
    except pygame.error as err:
        print(f"Hinweis: Sound-Objekt für {path} fehlgeschlagen ({err}), nutze Path-Fallback.")
        return path


def _play_sound_safely(sound_or_path, label: str = "", fallback_freq: float = 520.0):
    if not _ensure_mixer():
        print(f"Hinweis: Mixer nicht verfügbar für {label or 'unbekannt'}.")
        return
    if isinstance(sound_or_path, pygame.mixer.Sound):
        sound_or_path.play()
        print(f"Erfolg: Sound ({label}) abgespielt.")
        return
    if isinstance(sound_or_path, Path) and sound_or_path.exists():
        try:
            pygame.mixer.music.load(str(sound_or_path))
            pygame.mixer.music.play()
            print(f"Erfolg: Musik-Fallback ({label}) abgespielt -> {sound_or_path}")
            return
        except pygame.error as err:
            print(f"Fehler beim Abspielen von {sound_or_path} ({label}): {err}")

    beep = _make_fallback_beep(freq=fallback_freq)
    if beep is not None:
        beep.play()
        print(f"Hinweis: Beep-Fallback für ({label}) abgespielt.")


def show_welcome_screen(welcome_frames, welcome_sound) -> bool:
    _play_sound_safely(welcome_sound, "Welcome", fallback_freq=587.33)
    if not welcome_frames:
        return True

    frame_idx = 0
    elapsed_ms = 0
    total_shown_ms = 0
    max_intro_ms = 2200

    while total_shown_ms < max_intro_ms:
        dt = clock.tick(60)
        elapsed_ms += dt
        total_shown_ms += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                return True
            if event.type == pygame.MOUSEBUTTONDOWN:
                return True

        surf, duration = welcome_frames[frame_idx]
        if elapsed_ms >= duration:
            elapsed_ms = 0
            frame_idx = (frame_idx + 1) % len(welcome_frames)
            surf, _ = welcome_frames[frame_idx]

        screen.blit(surf, (0, 0))
        hint = small_font.render("Taste oder Klick zum Starten", True, WHITE)
        screen.blit(hint, (20, HEIGHT - 35))
        pygame.display.flip()

    return True


def jumpandrun():
    global screen, clock, font, small_font
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Welcome to Jump and Run")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 32)
    small_font = pygame.font.Font(None, 24)

    welcome_fallback = _make_fallback_surface(WIDTH, HEIGHT, bg_color=BLUE, label="Jump & Run")
    thanks_fallback = _make_fallback_surface(180, 120, bg_color=DARK_GREEN, label="Thanks!")
    win_fallback = _make_fallback_surface(220, 140, bg_color=GREEN, label="You Win!")
    lost_fallback = _make_fallback_surface(220, 140, bg_color=(160, 45, 45), label="Game Over")

    welcome_frames = _load_gif_frames(WELCOME_PATH, WIDTH, HEIGHT, fallback_surface=welcome_fallback)
    thanks_frames = _load_gif_frames(THANKS_IMAGE_PATH, 180, 120, fallback_surface=thanks_fallback)
    playing_bg = load_image_safely(PLAYING_IMAGE_PATH, scale_size=(WIDTH, HEIGHT), convert_alpha=False, fallback_surface=None)
    win_img = load_image_safely(WIN_IMAGE_PATH, scale_size=(220, 140), convert_alpha=True, fallback_surface=win_fallback)
    lost_img = load_image_safely(LOST_IMAGE_PATH, scale_size=(220, 140), convert_alpha=True, fallback_surface=lost_fallback)

    welcome_sound = _load_sound_safely(WELCOME_SOUND_PATH, "Welcome", fallback_freq=587.33)
    win_sound = _load_sound_safely(WIN_SOUND_PATH, "Win", fallback_freq=783.99)
    gameover_sound = _load_sound_safely(GAMEOVER_SOUND_PATH, "Game Over", fallback_freq=220.0)

    if not show_welcome_screen(welcome_frames, welcome_sound):
        pygame.quit()
        sys.exit()

    player = pygame.Rect(80, 380, 35, 50)
    velocity_y = 0.0
    score = 0
    game_won = False
    game_lost = False
    won_sound_played = False
    lost_sound_played = False
    thanks_frame_idx = 0
    thanks_elapsed_ms = 0
    coins: list[pygame.Rect] = []

    # 30-Sekunden-Timer & Lava
    lava_delay_seconds = 30.0
    elapsed_seconds = 0.0
    lava_active = False
    lava_y = float(HEIGHT)
    lava_rise_speed = 38.0  # Pixel pro Sekunde

    def reset_game():
        nonlocal player, velocity_y, score, game_won, game_lost
        nonlocal won_sound_played, lost_sound_played, thanks_frame_idx, thanks_elapsed_ms, coins
        nonlocal elapsed_seconds, lava_active, lava_y
        player = pygame.Rect(80, 380, 35, 50)
        velocity_y = 0.0
        score = 0
        game_won = False
        game_lost = False
        won_sound_played = False
        lost_sound_played = False
        thanks_frame_idx = 0
        thanks_elapsed_ms = 0
        elapsed_seconds = 0.0
        lava_active = False
        lava_y = float(HEIGHT)
        coins = [
            pygame.Rect(230, 330, 20, 20),
            pygame.Rect(450, 260, 20, 20),
            pygame.Rect(700, 190, 20, 20),
        ]

    reset_game()

    speed = 5
    jump_strength = -13.0
    gravity = 0.6
    on_ground = False

    platforms = [
        pygame.Rect(0, 450, 900, 50),
        pygame.Rect(180, 370, 150, 20),
        pygame.Rect(400, 300, 150, 20),
        pygame.Rect(650, 230, 150, 20),
    ]

    goal = pygame.Rect(820, 170, 35, 60)

    running = True
    print_thanks = True

    while running:
        dt = clock.tick(60)
        dt_seconds = dt / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                if event.key == pygame.K_r:
                    reset_game()
                    print_thanks = True

                if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    if on_ground and not game_won and not game_lost:
                        velocity_y = jump_strength

        keys = pygame.key.get_pressed()

        if not game_won and not game_lost:
            elapsed_seconds += dt_seconds
            if elapsed_seconds >= lava_delay_seconds:
                lava_active = True
                lava_y = max(0.0, lava_y - lava_rise_speed * dt_seconds)

            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                player.x -= speed
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                player.x += speed

            player.left = max(player.left, 0)
            player.right = min(player.right, WIDTH)

            velocity_y += gravity
            player.y += int(velocity_y)

            on_ground = False
            for platform in platforms:
                if player.colliderect(platform) and velocity_y >= 0:
                    player.bottom = platform.top
                    velocity_y = 0.0
                    on_ground = True

            for coin in coins[:]:
                if player.colliderect(coin):
                    coins.remove(coin)
                    score += 1

            if player.colliderect(goal):
                game_won = True

            if lava_active:
                lava_rect = pygame.Rect(0, int(lava_y), WIDTH, HEIGHT - int(lava_y) + 10)
                if player.colliderect(lava_rect):
                    game_lost = True

            if player.top > HEIGHT:
                game_lost = True

        # Drawing
        if playing_bg is not None:
            screen.blit(playing_bg, (0, 0))
        else:
            screen.fill(SKY)
            pygame.draw.circle(screen, WHITE, (150, 80), 25)
            pygame.draw.circle(screen, WHITE, (180, 80), 35)
            pygame.draw.circle(screen, WHITE, (215, 80), 25)

        for platform in platforms:
            pygame.draw.rect(screen, DARK_GREEN, platform)
            pygame.draw.rect(
                screen,
                GREEN,
                (platform.x, platform.y, platform.width, 7),
            )

        for coin in coins:
            pygame.draw.ellipse(screen, YELLOW, coin)

        pygame.draw.rect(screen, BLACK, (goal.x, goal.y, 5, goal.height))
        pygame.draw.polygon(
            screen,
            (220, 40, 40),
            [
                (goal.x + 5, goal.y),
                (goal.x + 35, goal.y + 12),
                (goal.x + 5, goal.y + 24),
            ],
        )

        pygame.draw.rect(screen, BLUE, player)

        if lava_active and lava_y < HEIGHT:
            lava_top = int(lava_y)
            pygame.draw.rect(screen, LAVA_RED, (0, lava_top, WIDTH, HEIGHT - lava_top))
            pygame.draw.rect(screen, LAVA_ORANGE, (0, lava_top, WIDTH, 8))

        text = font.render(f"Coins: {score}", True, BLACK)
        screen.blit(text, (20, 20))

        remaining = max(0.0, lava_delay_seconds - elapsed_seconds)
        if not lava_active:
            timer_label = f"Lava in: {remaining:.1f}s"
            timer_color = BLACK
        else:
            timer_label = "LAVA RISING!"
            timer_color = LAVA_RED
        timer_text = font.render(timer_label, True, timer_color)
        screen.blit(timer_text, (WIDTH - timer_text.get_width() - 20, 20))

        if game_won:
            if not won_sound_played:
                _play_sound_safely(win_sound, "Win", fallback_freq=783.99)
                won_sound_played = True
            message = font.render(
                "You win! Press 'R' to Restart or ESC to quit.",
                True,
                BLACK,
            )
            screen.blit(message, (WIDTH // 2 - 220, 50))
            if win_img is not None:
                screen.blit(win_img, (WIDTH // 2 - 235, 95))
            if thanks_frames:
                thanks_elapsed_ms += dt
                surf, duration = thanks_frames[thanks_frame_idx]
                if thanks_elapsed_ms >= duration:
                    thanks_elapsed_ms = 0
                    thanks_frame_idx = (thanks_frame_idx + 1) % len(thanks_frames)
                    surf, _ = thanks_frames[thanks_frame_idx]
                screen.blit(surf, (WIDTH // 2 + 10, 105))
            if print_thanks:
                print("Thanks for Playing Jump and Run")
                print_thanks = False
        elif game_lost:
            if not lost_sound_played:
                _play_sound_safely(gameover_sound, "Game Over", fallback_freq=220.0)
                lost_sound_played = True
            message = font.render(
                "You Lose! Press 'R' to Restart or ESC to quit.",
                True,
                BLACK,
            )
            screen.blit(message, (WIDTH // 2 - 220, 50))
            if lost_img is not None:
                screen.blit(lost_img, (WIDTH // 2 - 110, 95))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    jumpandrun()