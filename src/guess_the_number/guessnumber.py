import random
from pathlib import Path
import time

import pygame

MODULE_DIR = Path(__file__).resolve().parent
BASE_DIR = MODULE_DIR
PROJECT_ROOT = BASE_DIR.parent.parent
ASSET_DIR = PROJECT_ROOT / "assets"
IMAGES_DIR = ASSET_DIR / "images"
SOUNDS_DIR = ASSET_DIR / "sounds"


def _find_asset(filename: str, patterns: tuple[str, ...]) -> Path:
    search_roots = [
        IMAGES_DIR,
        SOUNDS_DIR,
        ASSET_DIR,
        BASE_DIR,
        BASE_DIR / "assets",
        BASE_DIR / "sounds",
        BASE_DIR / "images",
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
    "Thanks.gif",
    ("*thanks*.gif", "*thanks*.jpg", "*thanks*.png"),
)
DRAW_IMAGE_PATH = _find_asset(
    "Draw.gif",
    ("*draw*.gif", "*draw*.jpg", "*draw*.png", "*tie*.gif", "*tie*.jpg", "*tie*.png"),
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


WIN_SOUND_PATH = find_win_sound()
DRAW_SOUND_PATH = find_draw_sound()
GAMEOVER_SOUND_PATH = find_gameover_sound()


def _load_gif_frames(
    image_path: Path, width: int, height: int
) -> list[tuple[pygame.Surface, int]] | None:
    if not image_path.exists():
        print(f"Hinweis: GIF-Datei nicht gefunden unter {image_path}")
        return None
    try:
        from PIL import Image, ImageSequence
    except ImportError:
        print("Hinweis: Pillow (PIL) nicht installiert – GIF-Frames können nicht geladen werden.")
        return None

    frames: list[tuple[pygame.Surface, int]] = []
    try:
        with Image.open(image_path) as pil_img:
            for frame in ImageSequence.Iterator(pil_img):
                duration = max(20, int(frame.info.get("duration", 80)))
                rgba_frame = frame.convert("RGBA")
                surface = pygame.image.frombuffer(
                    rgba_frame.tobytes(), rgba_frame.size, "RGBA"
                ).copy()
                scaled = pygame.transform.smoothscale(surface, (width, height))
                frames.append((scaled, duration))
    except Exception as err:
        print(f"Fehler beim Laden des GIFs {image_path}: {err}")
        return None

    if frames:
        print(f"Erfolg: GIF geladen ({len(frames)} Frames) -> {image_path}")
    return frames if frames else None


def _load_static_image(image_path: Path, width: int, height: int) -> pygame.Surface | None:
    if not image_path.exists():
        print(f"Hinweis: Bilddatei nicht gefunden unter {image_path}")
        return None
    try:
        surf = pygame.image.load(str(image_path)).convert_alpha()
        return pygame.transform.smoothscale(surf, (width, height))
    except pygame.error as err:
        print(f"Fehler beim Laden des Bildes {image_path}: {err}")
        return None


def _ensure_mixer() -> bool:
    if pygame.mixer.get_init() is not None:
        return True
    try:
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.mixer.init()
        return True
    except pygame.error as err:
        print(f"Fehler beim Initialisieren des Mixers: {err}")
        return False


def _load_sound_safely(path: Path, label: str = ""):
    if not path.exists():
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


def _play_sound_safely(sound_or_path, label: str = "", wait_seconds: float = 0.0):
    if sound_or_path is None or not _ensure_mixer():
        return
    if isinstance(sound_or_path, pygame.mixer.Sound):
        sound_or_path.play()
        print(f"Erfolg: Sound ({label}) abgespielt.")
    elif isinstance(sound_or_path, Path) and sound_or_path.exists():
        try:
            pygame.mixer.music.load(str(sound_or_path))
            pygame.mixer.music.play()
            print(f"Erfolg: Musik-Fallback ({label}) abgespielt -> {sound_or_path}")
        except pygame.error as err:
            print(f"Fehler beim Abspielen von {sound_or_path} ({label}): {err}")
            return

    if wait_seconds > 0:
        time.sleep(wait_seconds)


def _show_outcome_media(
    title: str,
    subtitle: str,
    gif_path: Path | None = None,
    static_path: Path | None = None,
    duration_ms: int = 3200,
):
    """Öffnet ein kleines Pygame-Fenster und zeigt ein animiertes GIF oder ein statisches Bild."""
    pygame.init()
    screen = pygame.display.set_mode((520, 420))
    pygame.display.set_caption(title)
    clock = pygame.time.Clock()
    font_title = pygame.font.Font(None, 38)
    font_sub = pygame.font.Font(None, 26)

    gif_frames = _load_gif_frames(gif_path, 360, 240) if gif_path else None
    static_img = None
    if not gif_frames and static_path:
        static_img = _load_static_image(static_path, 360, 240)

    frame_idx = 0
    frame_timer_ms = 0
    elapsed_ms = 0

    while elapsed_ms < duration_ms:
        dt_ms = clock.tick(30)
        elapsed_ms += dt_ms

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                elapsed_ms = duration_ms
                break
            if event.type == pygame.KEYDOWN and event.key in (
                pygame.K_ESCAPE,
                pygame.K_RETURN,
                pygame.K_SPACE,
            ):
                elapsed_ms = duration_ms
                break

        screen.fill((20, 24, 34))

        title_surf = font_title.render(title, True, (255, 220, 80))
        screen.blit(title_surf, title_surf.get_rect(center=(260, 42)))

        if gif_frames:
            frame_timer_ms += dt_ms
            _, dur = gif_frames[frame_idx]
            if frame_timer_ms >= dur:
                frame_timer_ms = 0
                frame_idx = (frame_idx + 1) % len(gif_frames)
            surf, _ = gif_frames[frame_idx]
            screen.blit(surf, surf.get_rect(center=(260, 200)))
        elif static_img is not None:
            screen.blit(static_img, static_img.get_rect(center=(260, 200)))

        sub_surf = font_sub.render(subtitle, True, (240, 240, 245))
        screen.blit(sub_surf, sub_surf.get_rect(center=(260, 365)))

        pygame.display.flip()

    pygame.display.quit()


def play_guess_the_number(
    min_zahl: int = 1,
    max_zahl: int = 10,
    max_versuche: int = 7,
) -> int:
    """Startet das Zahlenraten-Spiel, spielt End-Sounds ab und gibt Punkte zurück."""
    geheimzahl = random.randint(min_zahl, max_zahl)
    versuche = 0

    win_sound = _load_sound_safely(WIN_SOUND_PATH, "WIN")
    gameover_sound = _load_sound_safely(GAMEOVER_SOUND_PATH, "GAMEOVER")
    draw_sound = _load_sound_safely(DRAW_SOUND_PATH, "DRAW")

    print("\nWelcome to the Guess the Number Game")
    print(f"Ich habe mir eine Zahl zwischen {min_zahl} und {max_zahl} ausgedacht.")
    print(f"Du hast {max_versuche} Versuche.\n")

    while versuche < max_versuche:
        verbleibend = max_versuche - versuche
        eingabe = input(
            f"Versuch {versuche + 1}/{max_versuche} ({verbleibend} übrig) – Deine Zahl: "
        ).strip()

        try:
            tipp = int(eingabe)
        except ValueError:
            print("Bitte eine gültige Ganzzahl eingeben (z. B. 42).\n")
            continue

        if tipp < min_zahl or tipp > max_zahl:
            print(f"Bitte eine Zahl zwischen {min_zahl} und {max_zahl} wählen.\n")
            continue

        versuche += 1

        if tipp < geheimzahl:
            print("Zu niedrig! Versuche eine grössere Zahl.\n")
        elif tipp > geheimzahl:
            print("Zu hoch! Versuche eine kleinere Zahl.\n")
        else:
            punkte = (max_versuche - versuche + 1) * 10
            print(
                f"Richtig! Die Zahl war {geheimzahl}. "
                f"Du hast sie in {versuche} Versuch(en) erraten (+{punkte} Punkte)!\n"
            )
            _play_sound_safely(win_sound, "WIN")
            _show_outcome_media(
                title="Gewonnen!",
                subtitle=f"Zahl {geheimzahl} in {versuche} Versuch(en) erraten (+{punkte} Pkt)",
                gif_path=None,
                static_path=WIN_IMAGE_PATH,
                duration_ms=3200,
            )
            return punkte

        if versuche == 4:
            print(f"Gleichstand (Draw)! Du hast bereits {versuche} Versuche verbraucht.\n")
            _play_sound_safely(draw_sound, "DRAW")
            _show_outcome_media(
                title="Gleichstand (Draw)!",
                subtitle=f"Du hast bereits {versuche} Versuche verbraucht.",
                gif_path=DRAW_IMAGE_PATH,
                static_path=None,
                duration_ms=3200,
            )

    if versuche == 7:
        print(f"Leider keine Versuche mehr! Die gesuchte Zahl war {geheimzahl}.\n")
        _play_sound_safely(gameover_sound, "GAMEOVER")
        _show_outcome_media(
            title="Game Over!",
            subtitle=f"Die gesuchte Zahl wäre {geheimzahl} gewesen.",
            gif_path=None,
            static_path=LOST_IMAGE_PATH,
            duration_ms=3200,
        )
        return 0

    return 0



def show_thanks_and_draw_demo():
    """Zeigt optional Draw.gif und Thanks.gif im Pygame-Fenster an."""
    draw_sound = _load_sound_safely(DRAW_SOUND_PATH, "DRAW")
    _play_sound_safely(draw_sound, "DRAW")
    _show_outcome_media(
        title="Unentschieden!",
        subtitle="Gleichstand – Draw.gif",
        gif_path=DRAW_IMAGE_PATH,
        duration_ms=2800,
    )
    _show_outcome_media(
        title="Danke fürs Spielen!",
        subtitle="Thanks.gif",
        gif_path=THANKS_IMAGE_PATH,
        duration_ms=2800,
    )


def guess_the_number() -> int:
    """Alias-Funktion, falls ein Launcher nach guess_the_number() sucht."""
    return play_guess_the_number()


if __name__ == "__main__":
    play_guess_the_number()