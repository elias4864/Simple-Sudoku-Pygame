import random
from pathlib import Path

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


def _ensure_mixer() -> bool:
    if pygame.mixer.get_init() is not None:
        return True
    try:
        pygame.mixer.pre_init(44100, -16, 2, 512)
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


def _play_sound_safely(sound_or_path, label: str = ""):
    if sound_or_path is None or not _ensure_mixer():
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
        except pygame.error as err:
            print(f"Fehler beim Abspielen von {sound_or_path} ({label}): {err}")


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
            return punkte

    print(f"Leider keine Versuche mehr! Die gesuchte Zahl war {geheimzahl}.\n")
    _play_sound_safely(gameover_sound, "GAMEOVER")
    return 0


def guess_the_number() -> int:
    """Alias-Funktion, falls ein Launcher nach guess_the_number() sucht."""
    return play_guess_the_number()


if __name__ == "__main__":
    play_guess_the_number()