from fnmatch import fnmatch
import json
from pathlib import Path
import random
import time

import pygame


MODULE_DIR = Path(__file__).resolve().parent
BASE_DIR = MODULE_DIR
PROJECT_ROOT = BASE_DIR.parent.parent
ASSET_DIR = PROJECT_ROOT / "assets"
IMAGES_DIR = ASSET_DIR / "images"
SOUNDS_DIR = ASSET_DIR / "sounds"
HIGHSCORE_PATH = MODULE_DIR / "guess_highscore.json"

RUNDEN = 10
ZEITLIMIT_SEK = 30

DIFFICULTIES: dict[str, dict] = {
    "1": {"name": "Leicht", "min": 1, "max": 10, "attempts": 5, "mult": 1.0},
    "2": {"name": "Mittel", "min": 1, "max": 50, "attempts": 6, "mult": 1.5},
    "3": {"name": "Schwer", "min": 1, "max": 100, "attempts": 7, "mult": 2.0},
    "4": {"name": "Extrem", "min": 1, "max": 1000, "attempts": 10, "mult": 3.0},
}

ZAHL_BEREICHE: dict[str, tuple[int, int]] = {
    "+": (10, 99),
    "-": (10, 99),
    "*": (3, 15),
    "//": (10, 120),
    "%": (10, 99),
    "**": (2, 7),
}

_ASSET_CACHE: list[Path] | None = None


def _get_asset_files() -> list[Path]:
    """Indiziert alle Asset-Dateien einmalig für schnelle Suche."""
    global _ASSET_CACHE
    if _ASSET_CACHE is not None:
        return _ASSET_CACHE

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
    files: list[Path] = []
    seen_files: set[Path] = set()

    for root in search_roots:
        resolved = root.resolve()
        if resolved not in seen_roots and resolved.exists():
            seen_roots.append(resolved)
            for item in resolved.rglob("*"):
                if item.is_file() and item not in seen_files:
                    seen_files.add(item)
                    files.append(item)

    _ASSET_CACHE = files
    return _ASSET_CACHE


def _find_asset(filename: str, patterns: tuple[str, ...]) -> Path:
    all_files = _get_asset_files()
    target_lower = filename.lower()
    for f in all_files:
        if f.name.lower() == target_lower:
            return f

    for pattern in patterns:
        pat_lower = pattern.lower()
        for f in all_files:
            if fnmatch(f.name.lower(), pat_lower):
                return f

    return IMAGES_DIR / filename


def _find_first_existing(candidates: list[Path]) -> Path | None:
    for path in candidates:
        if path is not None and path.exists():
            return path
    return None


WIN_IMAGE_PATH = _find_asset("Win2.gif", ("*win2*.gif", "*win*.gif", "*win*.jpg"))
LOST_IMAGE_PATH = _find_asset(
    "Lost.jpg",
    ("*lost*.jpg", "*lost*.jpeg", "*lost*.png", "*gameover*.jpg", "*gameover*.png"),
)
THANKS_IMAGE_PATH = _find_asset(
    "Thanking.gif",
    ("*thanking*.gif", "*thanks*.gif", "*thanks*.jpg", "*thanks*.png"),
)
DRAW_IMAGE_PATH = _find_asset(
    "Draw.gif",
    ("*draw*.gif", "*draw*.jpg", "*draw*.png", "*tie*.gif", "*tie*.jpg", "*tie*.png"),
)
WELCOME_PATH = _find_asset(
    "Welcome.gif",
    ("*welcome*.gif", "*welcome*.jpg", "*welcome*.jpeg", "*welcome*.png", "*start*.gif", "*start*.png"),
)
GAME_OVER_PATH = _find_asset(
    "Game Over.gif",
    ("*gameover*.gif", "*game-over*.gif", "*game_over*.gif", "*game over*.gif"),
)
HURRY_PATH = _find_asset(
    "Hurry.gif",
    ("*hurry*.gif", "*hurry*.jpg", "*hurry*.jpeg", "*hurry*.png"),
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
WELCOME_SOUND_PATH = find_welcome_sound()
DRAW_SOUND_PATH = find_draw_sound()
GAMEOVER_SOUND_PATH = find_gameover_sound()


# ==============================================================================
# HIGHSCORES & STATISTIKEN
# ==============================================================================
def load_highscores() -> dict[str, int]:
    defaults = {
        "best_score": 0,
        "games_played": 0,
        "wins": 0,
        "current_streak": 0,
        "best_streak": 0,
        "best_math_score": 0,
    }
    if not HIGHSCORE_PATH.exists():
        return defaults
    try:
        data = json.loads(HIGHSCORE_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {k: int(data.get(k, v)) for k, v in defaults.items()}
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        pass
    return defaults


def save_highscores(stats: dict[str, int]) -> None:
    try:
        HIGHSCORE_PATH.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    except OSError as err:
        print(f"Hinweis: Highscore konnte nicht gespeichert werden ({err}).")


def record_guess_result(stats: dict[str, int], won: bool, score: int) -> None:
    stats["games_played"] += 1
    if won:
        stats["wins"] += 1
        stats["current_streak"] += 1
        stats["best_streak"] = max(stats["best_streak"], stats["current_streak"])
        stats["best_score"] = max(stats["best_score"], score)
    else:
        stats["current_streak"] = 0
    save_highscores(stats)


# ==============================================================================
# LOGIK: TEMPERATUR-HINWEISE, TIPPS & MATHE-AUFGABEN
# ==============================================================================
def get_temperature_hint(guess: int, secret: int, prev_diff: int | None = None) -> str:
    """Gibt einen anschaulichen Heiß/Kalt-Hinweis (und Vergleich zum letzten Tipp)."""
    diff = abs(guess - secret)
    if diff <= 3:
        temp = "🔥 Kochend heiß!"
    elif diff <= 10:
        temp = "♨️ Warm!"
    elif diff <= 25:
        temp = "🌤️ Lauwarm."
    else:
        temp = "❄️ Eiskalt!"

    if prev_diff is not None and prev_diff != diff:
        trend = " (Wärmer als vorher!)" if diff < prev_diff else " (Kälter als vorher!)"
        return temp + trend
    return temp


def generate_clue(secret: int, min_zahl: int, max_zahl: int, hint_index: int) -> str:
    """Erzeugt hilfreiche mathematische Hinweise für die gesuchte Zahl."""
    if hint_index == 0:
        paritaet = "gerade" if secret % 2 == 0 else "ungerade"
        mitte = (min_zahl + max_zahl) // 2
        lage = f"größer als {mitte}" if secret > mitte else f"kleiner oder gleich {mitte}"
        return f"Die Zahl ist {paritaet} und {lage}."

    span = max(4, (max_zahl - min_zahl) // 5)
    low = max(min_zahl, secret - random.randint(1, span // 2))
    high = min(max_zahl, low + span)
    if secret % 5 == 0:
        return f"Die Zahl ist durch 5 teilbar und liegt zwischen {low} und {high}."
    if secret % 3 == 0:
        return f"Die Zahl ist durch 3 teilbar und liegt zwischen {low} und {high}."
    return f"Die Zahl liegt im Bereich [{low} .. {high}]."


def _berechne_loesung(zahl1: int, zahl2: int, operator: str) -> int:
    """Berechnet das Ergebnis für zwei Zahlen und einen Operator."""
    if operator == "+":
        return zahl1 + zahl2
    if operator == "-":
        return zahl1 - zahl2
    if operator == "*":
        return zahl1 * zahl2
    if operator in ("/", "//"):
        if zahl2 == 0:
            raise ZeroDivisionError("Division durch 0 ist nicht erlaubt.")
        return zahl1 // zahl2
    if operator == "%":
        if zahl2 == 0:
            raise ZeroDivisionError("Modulo durch 0 ist nicht erlaubt.")
        return zahl1 % zahl2
    if operator == "**":
        return zahl1 ** zahl2
    raise ValueError(f"Unbekannter Operator: {operator}, bitte einen gültigen eingeben")


def _erzeuge_aufgabe(runde: int, faktor: float, operatoren: list[str]) -> tuple[str, int]:
    """Erzeugt eine Rechenaufgabe inklusive Lösung passend zur Runde und Schwierigkeit."""
    op = operatoren[runde % len(operatoren)]
    min_val, max_val = ZAHL_BEREICHE[op]
    obergrenze = max(min_val + 1, int(max_val * faktor))

    if op == "**":
        basis = random.randint(2, min(6, max(2, int(3 + faktor))))
        exponent = random.randint(2, 3 if runde < 5 else 4)
        return f"{basis} ** {exponent}", _berechne_loesung(basis, exponent, op)

    if op in ("//", "%"):
        zahl2 = random.randint(2, max(3, min(15, obergrenze // 4)))
        zahl1 = random.randint(zahl2, max(zahl2 + 1, obergrenze))
        return f"{zahl1} {op} {zahl2}", _berechne_loesung(zahl1, zahl2, op)

    zahl1 = random.randint(min_val, obergrenze)
    zahl2 = random.randint(min_val, obergrenze)
    if op == "-" and zahl2 > zahl1:
        zahl1, zahl2 = zahl2, zahl1
    return f"{zahl1} {op} {zahl2}", _berechne_loesung(zahl1, zahl2, op)


# ==============================================================================
# MEDIEN & AUDIO
# ==============================================================================
def _load_gif_frames(
    image_path: Path, width: int, height: int
) -> list[tuple[pygame.Surface, int]] | None:
    if not image_path.exists():
        return None
    try:
        from PIL import Image, ImageSequence
    except ImportError:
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

    return frames if frames else None


def _load_static_image(image_path: Path, width: int, height: int) -> pygame.Surface | None:
    if not image_path.exists():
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
    except pygame.error:
        return False


def _load_sound_safely(path: Path, label: str = ""):
    if not path.exists() or not _ensure_mixer():
        return None
    try:
        return pygame.mixer.Sound(str(path))
    except pygame.error:
        return path


def _play_sound_safely(sound_or_path, label: str = "", wait_seconds: float = 0.0):
    if sound_or_path is None or not _ensure_mixer():
        return
    if isinstance(sound_or_path, pygame.mixer.Sound):
        sound_or_path.play()
    elif isinstance(sound_or_path, Path) and sound_or_path.exists():
        try:
            pygame.mixer.music.load(str(sound_or_path))
            pygame.mixer.music.play()
        except pygame.error:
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
    """Zeigt ein animiertes GIF oder Bild im Pygame-Fenster an."""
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


def show_welcome_screen(
    min_zahl: int = 1,
    max_zahl: int = 10,
    max_versuche: int = 7,
    duration_ms: int = 2800,
):
    """Spielt den Welcome-Sound ab und zeigt die Begrüßungsanimation."""
    welcome_sound = _load_sound_safely(WELCOME_SOUND_PATH, "WELCOME")
    _play_sound_safely(welcome_sound, "WELCOME")

    is_gif = WELCOME_PATH.suffix.lower() == ".gif"
    _show_outcome_media(
        title="Willkommen beim Zahlenraten!",
        subtitle=f"Zahl zwischen {min_zahl} und {max_zahl} | {max_versuche} Versuche",
        gif_path=WELCOME_PATH if is_gif else None,
        static_path=None if is_gif else WELCOME_PATH,
        duration_ms=duration_ms,
    )


def show_welcome_animation(
    max_duration_sec: float = 3.0,
    size: tuple[int, int] = (520, 320),
    fps: int = 60,
) -> None:
    """Zeigt das Welcome-GIF über ein Clock-gesteuertes Fenster an."""
    welcome_sound = _load_sound_safely(WELCOME_SOUND_PATH, "WELCOME")
    _play_sound_safely(welcome_sound, "WELCOME")

    pygame.init()
    screen = pygame.display.set_mode(size)
    pygame.display.set_caption("Willkommen beim Mathe-Rätsel")
    frames = _load_gif_frames(WELCOME_PATH, size[0], size[1])
    if not frames:
        pygame.display.quit()
        return

    clock = pygame.time.Clock()
    max_duration_ms = max_duration_sec * 1000
    elapsed_total_ms = 0
    frame_index = 0
    elapsed_in_frame = 0

    running = True
    while running:
        dt_ms = clock.tick(fps)
        elapsed_total_ms += dt_ms
        elapsed_in_frame += dt_ms

        for event in pygame.event.get():
            if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                running = False

        _, frame_dur = frames[frame_index]
        if elapsed_in_frame >= frame_dur:
            elapsed_in_frame = 0
            frame_index = (frame_index + 1) % len(frames)

        screen.fill((24, 28, 36))
        screen.blit(frames[frame_index][0], (0, 0))
        pygame.display.flip()

        if elapsed_total_ms >= max_duration_ms:
            running = False

    pygame.display.quit()


# ==============================================================================
# SPIELMODI
# ==============================================================================
def play_reverse_mode(min_zahl: int = 1, max_zahl: int = 100) -> int:
    """Reverse-Modus: Du denkst dir eine Zahl aus, die KI rät sie per binärer Suche."""
    print(f"\n=== Reverse-Modus: KI rät deine Zahl ({min_zahl}–{max_zahl}) ===")
    print("Denke dir eine Zahl aus und antworte mit:")
    print("  [h] höher  |  [t] tiefer  |  [r] richtig\n")

    low, high = min_zahl, max_zahl
    steps = 0

    while low <= high:
        steps += 1
        guess = (low + high) // 2
        ans = input(f"KI-Tipp #{steps}: Ist es {guess}? [h/t/r]: ").strip().lower()
        if ans in ("r", "richtig", "y", "ja"):
            print(f"🤖 Geschafft! Ich habe deine Zahl {guess} in {steps} Schritten erraten!\n")
            return steps
        if ans in ("h", "hoeher", "höher"):
            low = guess + 1
        elif ans in ("t", "tiefer", "n", "niedriger"):
            high = guess - 1
        else:
            print("Bitte 'h' (höher), 't' (tiefer) oder 'r' (richtig) eingeben.")
            steps -= 1

    print("🤔 Deine Angaben widersprechen sich – keine Zahl im Bereich übrig!\n")
    return 0


def play_guess_the_number(
    min_zahl: int = 1,
    max_zahl: int = 50,
    max_versuche: int = 6,
    multiplikator: float = 1.5,
) -> int:
    """Startet das Zahlenraten-Spiel mit Heiß/Kalt-Hinweisen, Tipps und Highscore."""
    stats = load_highscores()
    show_welcome_screen(
        min_zahl=min_zahl,
        max_zahl=max_zahl,
        max_versuche=max_versuche,
    )

    geheimzahl = random.randint(min_zahl, max_zahl)
    versuche = 0
    tipps_genutzt = 0
    prev_diff: int | None = None
    start_time = time.perf_counter()

    win_sound = _load_sound_safely(WIN_SOUND_PATH, "WIN")
    gameover_sound = _load_sound_safely(GAMEOVER_SOUND_PATH, "GAMEOVER")
    draw_sound = _load_sound_safely(DRAW_SOUND_PATH, "DRAW")

    print("\n=== Guess the Number ===")
    print(f"Ich habe mir eine Zahl zwischen {min_zahl} und {max_zahl} ausgedacht.")
    print(f"Du hast {max_versuche} Versuche. Eingabe 'tipp' für Hinweis (max. 2).\n")

    while versuche < max_versuche:
        verbleibend = max_versuche - versuche
        eingabe = input(
            f"Versuch {versuche + 1}/{max_versuche} ({verbleibend} übrig) – Zahl oder 'tipp': "
        ).strip().lower()

        if eingabe in ("tipp", "hint", "h"):
            if tipps_genutzt >= 2:
                print("Du hast bereits alle 2 Hinweise genutzt!\n")
            else:
                print(f"💡 Hinweis: {generate_clue(geheimzahl, min_zahl, max_zahl, tipps_genutzt)}\n")
                tipps_genutzt += 1
            continue

        try:
            tipp = int(eingabe)
        except ValueError:
            print("Bitte eine gültige Ganzzahl eingeben (oder 'tipp').\n")
            continue

        if tipp < min_zahl or tipp > max_zahl:
            print(f"Bitte eine Zahl zwischen {min_zahl} und {max_zahl} wählen.\n")
            continue

        versuche += 1
        verbleibend_danach = max_versuche - versuche

        if tipp == geheimzahl:
            dauer_sek = time.perf_counter() - start_time
            basis_punkte = (max_versuche - versuche + 1) * 15
            zeit_bonus = max(0, int(20 - dauer_sek))
            abzug = tipps_genutzt * 10
            punkte = max(10, int((basis_punkte + zeit_bonus - abzug) * multiplikator))

            record_guess_result(stats, won=True, score=punkte)
            print(
                f"🎉 Richtig! Die Zahl war {geheimzahl} ({versuche} Versuch(e), {dauer_sek:.1f}s).\n"
                f"   Punkte: +{punkte} | Rekord: {stats['best_score']} | Serie: {stats['current_streak']}\n"
            )
            _play_sound_safely(win_sound, "WIN")
            _show_outcome_media(
                title="Gewonnen!",
                subtitle=f"Zahl {geheimzahl} in {versuche} Versuch(en) (+{punkte} Pkt)",
                gif_path=WIN_IMAGE_PATH if WIN_IMAGE_PATH.suffix.lower() == ".gif" else None,
                static_path=None if WIN_IMAGE_PATH.suffix.lower() == ".gif" else WIN_IMAGE_PATH,
                duration_ms=3000,
            )
            _show_outcome_media(
                title="Danke fürs Spielen!",
                subtitle=f"Highscore: {stats['best_score']} | Serie: {stats['current_streak']}",
                gif_path=THANKS_IMAGE_PATH if THANKS_IMAGE_PATH.suffix.lower() == ".gif" else None,
                static_path=None if THANKS_IMAGE_PATH.suffix.lower() == ".gif" else THANKS_IMAGE_PATH,
                duration_ms=2200,
            )
            return punkte

        richtung = "Zu niedrig! Höher." if tipp < geheimzahl else "Zu hoch! Tiefer."
        temp_hint = get_temperature_hint(tipp, geheimzahl, prev_diff=prev_diff)
        prev_diff = abs(tipp - geheimzahl)
        print(f"{richtung} {temp_hint}\n")

        if verbleibend_danach == 2 and max_versuche >= 5:
            _play_sound_safely(draw_sound, "DRAW")
            _show_outcome_media(
                title="Endspurt!",
                subtitle=f"Nur noch {verbleibend_danach} Versuche übrig!",
                gif_path=HURRY_PATH if HURRY_PATH.exists() else DRAW_IMAGE_PATH,
                duration_ms=2400,
            )

    record_guess_result(stats, won=False, score=0)
    print(f"Leider keine Versuche mehr! Die gesuchte Zahl war {geheimzahl}.\n")
    _play_sound_safely(gameover_sound, "GAMEOVER")
    _show_outcome_media(
        title="Game Over!",
        subtitle=f"Die gesuchte Zahl wäre {geheimzahl} gewesen.",
        gif_path=GAME_OVER_PATH,
        static_path=LOST_IMAGE_PATH,
        duration_ms=3000,
    )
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
        subtitle="Thanking.gif",
        gif_path=THANKS_IMAGE_PATH,
        duration_ms=2800,
    )




def guess_the_number() -> int:
    """Hauptmenü für Guess the Number (Schwierigkeiten, Reverse-Modus & Mathe-Rätsel)."""
    stats = load_highscores()
    print("\n=== GUESS THE NUMBER ===")
    print(
        f"Rekord: {stats['best_score']} Pkt | Siege: {stats['wins']}/{stats['games_played']} | "
        f"Beste Serie: {stats['best_streak']}"
    )
    print("\nModus bitte  auswählen:")
    for key, cfg in DIFFICULTIES.items():
        print(
            f"  [{key}] {cfg['name']}: {cfg['min']}–{cfg['max']} "
            f"({cfg['attempts']} Versuche, {cfg['mult']}x Punkte)"
        )
    print("  [R] Reverse-Modus (KI rät deine Zahl 1–100)")
    print("  [M] Mathe-Rätsel (10 Aufgaben gegen die Zeit)")

    while True:
        choice = input("Auswahl (1-4, R, M oder Enter für Mittel): ").strip().lower()
        if choice == "":
            choice = "2"
        if choice in DIFFICULTIES:
            cfg = DIFFICULTIES[choice]
            return play_guess_the_number(
                min_zahl=cfg["min"],
                max_zahl=cfg["max"],
                max_versuche=cfg["attempts"],
                multiplikator=cfg["mult"],
            )
        if choice == "r":
            return play_reverse_mode(1, 100)
        if choice == "m":
            return zahlenraten()
        print("Ungültige Auswahl. Bitte 1–4, R oder M eingeben.")


if __name__ == "__main__":
    guess_the_number()
