import io
import math
import struct
import sys
import wave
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


def _try_set_window_icon(path: Path | None) -> None:
    if path is None or not path.exists():
        return
    try:
        icon = pygame.image.load(str(path))
        pygame.display.set_icon(icon)
    except Exception:
        try:
            from PIL import Image

            with Image.open(path) as img:
                rgba = img.convert("RGBA")
                surface = pygame.image.frombuffer(rgba.tobytes(), rgba.size, "RGBA").copy()
                pygame.display.set_icon(surface)
        except Exception:
            pass


def _find_first_existing(candidates: list[Path]) -> Path | None:
    for path in candidates:
        if path is not None and path.exists():
            return path
    return None


WIN_IMAGE_PATH = _find_first_existing([
    _find_asset("Win2.gif", ("*win2*.gif", "*win*.gif"), IMAGES_DIR),
])

LOST_IMAGE_PATH = _find_first_existing([
    _find_asset("Lost.jpg", ("*lost*.jpg", "*lost*.jpeg", "*lost*.png"), IMAGES_DIR),
    _find_asset("Game Over.gif", ("*game over*.gif", "*gameover*.gif", "*gameover*.jpg", "*gameover*.png"), IMAGES_DIR),
])

PLAYING_IMAGE_PATH = _find_first_existing([
    _find_asset("Playing.webp", ("*playing*.webp", "*playing*.jpg", "*playing*.png", "*bg*.webp", "*bg*.jpg"), IMAGES_DIR),
])

DRAW_IMAGE_PATH = _find_first_existing([
    _find_asset("Draw.gif", ("*draw*.gif", "*draw*.jpg", "*draw*.png", "*tie*.gif", "*tie*.jpg", "*tie*.png"), IMAGES_DIR),
])

WELCOME_PATH = _find_first_existing([
    _find_asset("Welcome.gif", ("*welcome*.gif", "*welcome*.jpg", "*welcome*.jpeg", "*welcome*.png", "*start*.gif", "*start*.png"), IMAGES_DIR),
])

LOGO_PATH = _find_asset(
    "Jump.webp",
    ("*jump*.webp", "*jump*.jpg", "*jump*.png"),
    default_dir=IMAGES_DIR,
)

JUMP_RUN_PATH = _find_asset(
    "Jump and Run.webp",
    ("*jump and run*.webp", "*jumpandrun*.webp", "*jumpandrun*.png", "*jumpandrun*.jpeg"),
    default_dir=IMAGES_DIR,
)

CLOCK_CLICK_SOUND_PATH = _find_asset(
    "clock_click.mp3",
    ("*clock*click*.mp3", "*tick*.mp3", "*clock*.mp3", "*clock*click*.wav", "*tick*.wav"),
    default_dir=SOUNDS_DIR,
)


ARCADE_SOUND_PATH = _find_asset(
    "vadim_makes_sound-retro-arcade-player-jump-622945.mp3",
    ("*arcade*jump*.mp3", "*retro*jump*.mp3", "*retro*.mp3", "*arcade*.mp3"),
    default_dir=SOUNDS_DIR,
)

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


def _load_clock_click_sound() -> pygame.mixer.Sound | None:
    if not _ensure_mixer():
        return None
    if CLOCK_CLICK_SOUND_PATH.exists():
        try:
            sound = pygame.mixer.Sound(str(CLOCK_CLICK_SOUND_PATH))
            print(f"Erfolg: Sound (Clock Click) geladen -> {CLOCK_CLICK_SOUND_PATH}")
            return sound
        except pygame.error as err:
            print(f"Hinweis: Clock-Sound fehlgeschlagen ({err}), nutze Synth-Fallback.")
    return _make_clock_click_sound()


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


def _make_fallback_surface(width: int, height: int, bg_color=DARK_GREEN, label: str = "") -> pygame.Surface:
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    surf.fill(bg_color)
    pygame.draw.rect(surf, WHITE, surf.get_rect(), width=2, border_radius=8)
    if label:
        active_font = small_font if "small_font" in globals() and small_font is not None else pygame.font.Font(None, 24)
        txt = active_font.render(label, True, WHITE)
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
        try:
            from PIL import Image

            with Image.open(path) as pil_img:
                mode = "RGBA" if convert_alpha else "RGB"
                converted = pil_img.convert(mode)
                image = pygame.image.frombuffer(
                    converted.tobytes(), converted.size, mode
                ).copy()
                image = image.convert_alpha() if convert_alpha else image.convert()
                if scale_size is not None:
                    image = pygame.transform.scale(image, scale_size)
                print(f"Erfolg: Bild via PIL geladen -> {path} ({image.get_width()}x{image.get_height()} px)")
                return image
        except Exception as pil_err:
            print(f"Fehler beim Laden des Bildes {path}: {err} (PIL: {pil_err}) – nutze Fallback.")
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


def _play_sound_safely(sound_or_path, label: str = "", fallback_freq: float = 520.0, quiet: bool = False):
    if not _ensure_mixer():
        if not quiet:
            print(f"Hinweis: Mixer nicht verfügbar für {label or 'unbekannt'}.")
        return
    if isinstance(sound_or_path, pygame.mixer.Sound):
        sound_or_path.play()
        if not quiet:
            print(f"Erfolg: Sound ({label}) abgespielt.")
        return
    if isinstance(sound_or_path, Path) and sound_or_path.exists():
        try:
            pygame.mixer.music.load(str(sound_or_path))
            pygame.mixer.music.play()
            if not quiet:
                print(f"Erfolg: Musik-Fallback ({label}) abgespielt -> {sound_or_path}")
            return
        except pygame.error as err:
            if not quiet:
                print(f"Fehler beim Abspielen von {sound_or_path} ({label}): {err}")

    beep = _make_fallback_beep(freq=fallback_freq)
    if beep is not None:
        beep.play()
        if not quiet:
            print(f"Hinweis: Beep-Fallback für ({label}) abgespielt.")


def _load_animated_frames(
    image_path: Path | None,
    width: int,
    height: int,
    fallback_surface: pygame.Surface | None = None,
) -> list[tuple[pygame.Surface, int]] | None:
    if image_path is None or not image_path.exists():
        print(f"Hinweis: Animationsdatei nicht gefunden unter {image_path} – nutze Fallback.")
        return [(fallback_surface, 120)] if fallback_surface is not None else None

    if image_path.suffix.lower() in (".gif", ".webp"):
        try:
            from PIL import Image, ImageSequence

            frames: list[tuple[pygame.Surface, int]] = []
            with Image.open(image_path) as pil_img:
                n_frames = getattr(pil_img, "n_frames", 1)
                if n_frames > 1:
                    for frame in ImageSequence.Iterator(pil_img):
                        duration = max(20, int(frame.info.get("duration", 80)))
                        rgba = frame.convert("RGBA")
                        surf = pygame.image.frombuffer(
                            rgba.tobytes(), rgba.size, "RGBA"
                        ).copy()
                        scaled = pygame.transform.smoothscale(surface=surf, size=(width, height))
                        frames.append((scaled, duration))
                    if frames:
                        print(f"Erfolg: Animation geladen ({len(frames)} Frames) -> {image_path}")
                        return frames
        except ImportError:
            print("Hinweis: Pillow (PIL) nicht installiert – nutze statisches Bild.")
        except Exception as err:
            print(f"Fehler beim Laden der Animation {image_path}: {err} – nutze statisches Bild.")

    img = load_image_safely(
        image_path,
        scale_size=(width, height),
        convert_alpha=False,
        fallback_surface=fallback_surface,
    )
    return [(img, 100)] if img is not None else None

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
    global screen, clock, font, small_font, jump_surf
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Jump and Run")
    _try_set_window_icon(LOGO_PATH)

    clock = pygame.time.Clock()
    clock_click_sound = _load_clock_click_sound()
    font = pygame.font.Font(None, 32)
    small_font = pygame.font.Font(None, 24)

    welcome_fallback = _make_fallback_surface(WIDTH, HEIGHT, bg_color=BLUE, label="Jump & Run")
    win_fallback = _make_fallback_surface(220, 140, bg_color=GREEN, label="You Win!")
    lost_fallback = _make_fallback_surface(220, 140, bg_color=(160, 45, 45), label="Game Over")
    bg_fallback = _make_fallback_surface(WIDTH, HEIGHT, bg_color=SKY, label="")

    welcome_frames = _load_gif_frames(WELCOME_PATH, WIDTH, HEIGHT, fallback_surface=welcome_fallback)
    playing_bg_frames = _load_animated_frames(
        PLAYING_IMAGE_PATH,
        WIDTH,
        HEIGHT,
        fallback_surface=bg_fallback,
    )
    bg_frame_idx = 0
    bg_frame_elapsed_ms = 0
    playing_bg = load_image_safely(
        PLAYING_IMAGE_PATH,
        scale_size=(WIDTH, HEIGHT),
        convert_alpha=False,
        fallback_surface=bg_fallback,
    )


    win_img = load_image_safely(
        WIN_IMAGE_PATH,
        scale_size=(220, 140),
        convert_alpha=True,
        fallback_surface=win_fallback,
    )
    lost_img = load_image_safely(
        LOST_IMAGE_PATH,
        scale_size=(220, 140),
        convert_alpha=True,
        fallback_surface=lost_fallback,
    )
    logo_pc = load_image_safely(
        JUMP_RUN_PATH,
        scale_size=(220, 140),
        convert_alpha=True,
    )
    _ = logo_pc

    welcome_sound = _load_sound_safely(WELCOME_SOUND_PATH, "Welcome", fallback_freq=587.33)
    win_sound = _load_sound_safely(WIN_SOUND_PATH, "Win", fallback_freq=783.99)
    gameover_sound = _load_sound_safely(GAMEOVER_SOUND_PATH, "Game Over", fallback_freq=220.0)

    if not show_welcome_screen(welcome_frames, welcome_sound):
        pygame.quit()
        sys.exit()

    player = pygame.Rect(80, 380, 35, 50)
    player_fallback = _make_fallback_surface(player.width, player.height, bg_color=BLUE, label="P")
    jump_frames = _load_gif_frames(JUMP_RUN_PATH, player.width, player.height, fallback_surface=player_fallback)
    jump_frame_idx = 0
    jump_sound = _load_sound_safely(ARCADE_SOUND_PATH, "Jump", fallback_freq=660.0)
    jump_frame_elapsed_ms = 0

    velocity_y = 0.0
    score = 0
    game_won = False
    game_lost = False

    won_sound_played = False
    lost_sound_played = False
    coins: list[pygame.Rect] = []

    lava_delay_seconds = 30.0
    elapsed_seconds = 0.0
    lava_active = False
    lava_y = float(HEIGHT)
    lava_rise_speed = 38.0
    last_clock_tick_second: int | None = None

    def reset_game():
        nonlocal player, velocity_y, score, game_won, game_lost
        nonlocal won_sound_played, lost_sound_played, coins
        nonlocal elapsed_seconds, lava_active, lava_y, last_clock_tick_second
        nonlocal jump_frame_idx, jump_frame_elapsed_ms
        jump_frame_idx = 0
        jump_frame_elapsed_ms = 0
        player = pygame.Rect(80, 380, 35, 50)
        velocity_y = 0.0
        score = 0
        game_won = False
        game_lost = False
        won_sound_played = False
        lost_sound_played = False
        elapsed_seconds = 0.0
        lava_active = False
        lava_y = float(HEIGHT)
        last_clock_tick_second = None
        coins = [
            pygame.Rect(115, 360, 20, 20),
            pygame.Rect(315, 284, 20, 20),
            pygame.Rect(425, 246, 20, 20),
            pygame.Rect(725, 134, 20, 20),
            pygame.Rect(845, 58, 20, 20),
        ]

    reset_game()

    speed_px_per_sec = 300.0
    jump_strength = -13.0
    gravity = 0.6
    on_ground = False

    platforms = [
        pygame.Rect(0, 450, 900, 50),
        pygame.Rect(70, 400, 110, 20),
        pygame.Rect(170, 362, 110, 20),
        pygame.Rect(270, 324, 110, 20),
        pygame.Rect(380, 286, 110, 20),
        pygame.Rect(480, 248, 110, 20),
        pygame.Rect(580, 210, 110, 20),
        pygame.Rect(680, 174, 110, 20),
        pygame.Rect(765, 136, 100, 20),
        pygame.Rect(795, 98, 95, 20),
    ]

    goal = pygame.Rect(825, 78, 40, 20)
    running = True
    print_thanks = True

    while running:
        dt = clock.tick(60)
        dt_seconds = min(dt / 1000.0, 0.05)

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
                        on_ground = False

                        _play_sound_safely(jump_sound, "Jump", fallback_freq=660.0, quiet=True)
        keys = pygame.key.get_pressed()

        if not game_won and not game_lost:
            elapsed_seconds += dt_seconds
            if elapsed_seconds >= lava_delay_seconds:
                lava_active = True
                lava_y = max(0.0, lava_y - lava_rise_speed * dt_seconds)
            else:
                remaining_sec = int(math.ceil(lava_delay_seconds - elapsed_seconds))
                if remaining_sec > 0 and remaining_sec != last_clock_tick_second:
                    last_clock_tick_second = remaining_sec
                    _play_sound_safely(clock_click_sound, "Clock Click", fallback_freq=1350.0, quiet=True)


            move_dx = 0.0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                move_dx -= speed_px_per_sec * dt_seconds
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                move_dx += speed_px_per_sec * dt_seconds

            player.x += int(round(move_dx))
            player.left = max(player.left, 0)
            player.right = min(player.right, WIDTH)

            velocity_y += gravity * (dt_seconds * 60.0)
            player.y += int(round(velocity_y * (dt_seconds * 60.0)))

            on_ground = False
            for platform in platforms:
                if player.colliderect(platform):
                    if velocity_y >= 0 and player.bottom - int(round(velocity_y * (dt_seconds * 60.0))) <= platform.top + 8:
                        player.bottom = platform.top
                        velocity_y = 0.0
                        on_ground = True
                    elif velocity_y < 0:
                        player.top = platform.bottom
                        velocity_y = 0.0
            pygame.draw.rect(screen, BLUE, player)
            if not on_ground and jump_frames:
                jump_frame_elapsed_ms += dt
                _, frame_duration = jump_frames[jump_frame_idx]
                if jump_frame_elapsed_ms >= frame_duration:
                    jump_frame_elapsed_ms = 0
                    jump_frame_idx = (jump_frame_idx + 1) % len(jump_frames)
            else:
                jump_frame_idx = 0
                jump_frame_elapsed_ms = 0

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

                # 1. Hintergrund während des Spiels
            if playing_bg_frames:
                if not game_won and not game_lost and len(playing_bg_frames) > 1:
                    bg_frame_elapsed_ms += dt
                    _, bg_duration = playing_bg_frames[bg_frame_idx]
                    if bg_frame_elapsed_ms >= bg_duration:
                        bg_frame_elapsed_ms = 0
                        bg_frame_idx = (bg_frame_idx + 1) % len(playing_bg_frames)
                bg_surf, _ = playing_bg_frames[bg_frame_idx]
                screen.blit(bg_surf, (0, 0))
            else:
                screen.fill(SKY)
                pygame.draw.circle(screen, WHITE, (150, 80), 25)
                pygame.draw.circle(screen, WHITE, (180, 80), 35)
                pygame.draw.circle(screen, WHITE, (215, 80), 25)

                # 2. Welt zeichnen
            for platform in platforms:
                pygame.draw.rect(screen, DARK_GREEN, platform)
                pygame.draw.rect(screen, GREEN, (platform.x, platform.y, platform.width, 7))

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
            if not on_ground and jump_frames:
                jump_surf, _ = jump_frames[jump_frame_idx]
                screen.blit(jump_surf, player.topleft)
        else:
            pygame.draw.rect(screen, BLUE, player)

        if lava_active and lava_y < HEIGHT:
            lava_top = int(lava_y)
            pygame.draw.rect(screen, LAVA_RED, (0, lava_top, WIDTH, HEIGHT - lava_top))
            pygame.draw.rect(screen, LAVA_ORANGE, (0, lava_top, WIDTH, 8))



        # 3. HUD
        text = font.render(f"Coins: {score}", True, BLACK)
        screen.blit(text, (20, 20))

        remaining = max(0.0, lava_delay_seconds - elapsed_seconds)
        if not lava_active:
            timer_label = f"Lava in: {remaining:.1f}s"
            timer_color = BLACK
        else:
            timer_label = "LAVA IS RISING more and more !"
            timer_color = LAVA_RED
        timer_text = font.render(timer_label, True, timer_color)
        screen.blit(timer_text, (WIDTH - timer_text.get_width() - 20, 20))

        # 4. Endbildschirm (über das Spiel gelegt)
        if game_won:
            if not won_sound_played:
                _play_sound_safely(win_sound, "Win", fallback_freq=783.99)
                won_sound_played = True
            message = font.render("You win! Press 'R' to Restart or ESC to quit.", True, BLACK)
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 110))
            screen.blit(overlay, (0, 0))
            screen.blit(message, (WIDTH // 2 - message.get_width() // 2, 50))
            if win_img is not None:
                screen.blit(win_img, (WIDTH // 2 - win_img.get_width() // 2, 95))
            thanks = small_font.render("Thanks for Playing Jump and Run", True, WHITE)
            thanks_bg = pygame.Surface((thanks.get_width() + 16, thanks.get_height() + 8), pygame.SRCALPHA)
            thanks_bg.fill((0, 0, 0, 160))
            tx = WIDTH // 2 - thanks.get_width() // 2
            ty = 245
            screen.blit(thanks_bg, (tx - 8, ty - 4))
            screen.blit(thanks, (tx, ty))
            if print_thanks:
                print("Thanks for Playing Jump and Run")
                print_thanks = False

        elif game_lost:
            if not lost_sound_played:
                _play_sound_safely(gameover_sound, "Game Over", fallback_freq=220.0)
                lost_sound_played = True
            message = font.render("You Lose! Press 'R' to Restart or ESC to quit.", True, BLACK)
            screen.blit(message, (WIDTH // 2 - message.get_width() // 2, 50))
            if lost_img is not None:
                screen.blit(lost_img, (WIDTH // 2 - lost_img.get_width() // 2, 95))
            thanks = small_font.render("Thanks for Playing Jump and Run", True, WHITE)
            thanks_bg = pygame.Surface((thanks.get_width() + 16, thanks.get_height() + 8), pygame.SRCALPHA)
            thanks_bg.fill((0, 0, 0, 160))
            tx = WIDTH // 2 - thanks.get_width() // 2
            ty = 250
            screen.blit(thanks_bg, (tx - 8, ty - 4))
            screen.blit(thanks, (tx, ty))
            if print_thanks:
                print("Thanks for Playing Jump and Run")
                print_thanks = False

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    jumpandrun()