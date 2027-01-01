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

RUNDEN = 10
ZEITLIMIT_SEK = 100


def _find_asset(filename: str, patterns: tuple[str, ...]) -> Path:
    """Durchsucht alle Ordner im Root-Directory."""
    search_roots = [
        IMAGES_DIR,
        SOUNDS_DIR,
        ASSET_DIR,
        PROJECT_ROOT / "assets" / "sounds",
        PROJECT_ROOT / "assets" / "images",
        PROJECT_ROOT / "assets",
        BASE_DIR,
        BASE_DIR / "assets",
        BASE_DIR / "sounds",
        BASE_DIR / "images",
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
    return IMAGES_DIR / filename


LOGO_IMAGE_PATH = _find_asset(
    "Zahlenraten.webp",
    ("*zahlenraten*.png", "*zahlen*.jpeg", "*zahlen*.webp"),
)


def load_logo_image(size: tuple[int, int] | None = None) -> pygame.Surface | None:
    """Lädt das Logo sicher (inkl. PIL-Fallback für WebP) und skaliert es optional."""
    if not LOGO_IMAGE_PATH.exists():
        print(f"Hinweis: Logo nicht gefunden unter {LOGO_IMAGE_PATH}")
        return None
    try:
        surface = pygame.image.load(str(LOGO_IMAGE_PATH)).convert_alpha()
    except pygame.error as err:
        try:
            from PIL import Image

            with Image.open(LOGO_IMAGE_PATH) as pil_img:
                rgba = pil_img.convert("RGBA")
                surface = pygame.image.frombuffer(
                    rgba.tobytes(), rgba.size, "RGBA"
                ).copy()
        except Exception as pil_err:
            print(f"Fehler beim Laden des Logos {LOGO_IMAGE_PATH}: {err} / {pil_err}")
            return None

    if size is not None:
        surface = pygame.transform.smoothscale(surface, size)
    return surface


def _draw_title_with_logo(
    screen: pygame.Surface,
    title: str,
    font_title: pygame.font.Font,
    center_y: int = 44,
    logo_size: tuple[int, int] = (46, 46),
    gap: int = 12,
) -> None:
    """Zeichnet den Titel zentriert und das Logo direkt links daneben im Titelbereich."""
    title_surf = font_title.render(title, True, (255, 220, 80))
    logo_surf = load_logo_image(logo_size)

    if logo_surf is None:
        screen.blit(title_surf, title_surf.get_rect(center=(screen.get_width() // 2, center_y)))
        return

    total_w = logo_surf.get_width() + gap + title_surf.get_width()
    start_x = (screen.get_width() - total_w) // 2

    logo_rect = logo_surf.get_rect(midleft=(start_x, center_y))
    title_rect = title_surf.get_rect(midleft=(logo_rect.right + gap, center_y))

    screen.blit(logo_surf, logo_rect)
    screen.blit(title_surf, title_rect)


# Obergrenzen und Steigerung pro Runde für schwierigere Zufallszahlen
ZAHL_BEREICHE: dict[str, tuple[int, int]] = {
    "+": (10, 99),
    "-": (10, 99),
    "*": (3, 15),
    "//": (10, 120),
    "%": (10, 99),
    "**": (2, 7),
}


WIN_IMAGE_PATH = _find_asset("Win2.gif", ("*win*.gif",))
LOST_IMAGE_PATH = _find_asset(
    "Lost.jpg",
    ("*lost*.jpg", "*lost*.jpeg", "*lost*.png", "*gameover*.jpg", "*gameover*.png"),
)
THANKS_IMAGE_PATH = _find_asset(
    "Thanking.gif",
    ("*thanking*.gif", "*thanking*.jpg", "*thanking*.png"),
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


def _berechne_loesung(zahl1: int, zahl2: int, operator: str) -> int:
    """Berechnet das Ergebnis für zwei Zahlen und einen Operator."""
    if operator == "+":
        return zahl1 + zahl2
    if operator == "-":
        return zahl1 - zahl2
    if operator == "*":
        return zahl1 * zahl2
    if operator == "/":
        if zahl2 == 0:
            raise ZeroDivisionError("Division durch 0 ist nicht erlaubt.")
        return zahl1 // zahl2
    if operator == "//":
        if zahl2 == 0:
            raise ZeroDivisionError("Ganzzahlige Division durch 0 ist nicht erlaubt.")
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
    """Öffnet ein kleines Pygame-Fenster und zeigt Logo im Titel sowie GIF/Bild."""
    pygame.init()
    win_size = (520, 420)
    screen = pygame.display.set_mode(win_size)
    pygame.display.set_caption(title)
    clock = pygame.time.Clock()
    font_title = pygame.font.Font(None, 34)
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
        _draw_title_with_logo(screen, title, font_title, center_y=44)

        if gif_frames:
            frame_timer_ms += dt_ms
            _, dur = gif_frames[frame_idx]
            if frame_timer_ms >= dur:
                frame_timer_ms = 0
                frame_idx = (frame_idx + 1) % len(gif_frames)
            surf, _ = gif_frames[frame_idx]
            screen.blit(surf, surf.get_rect(center=(260, 205)))
        elif static_img is not None:
            screen.blit(static_img, static_img.get_rect(center=(260, 205)))

        sub_surf = font_sub.render(subtitle, True, (240, 240, 245))
        screen.blit(sub_surf, sub_surf.get_rect(center=(260, 368)))

        pygame.display.flip()

    pygame.display.quit()


"""Kleinste Zahl, Maximale Anzahl Versuche"""
def show_welcome_screen(
    min_zahl: int = 1,
    max_zahl: int = 50,
    max_versuche: int = 7,
    duration_ms: int = 3200,
):
    """Spielt den Welcome-Sound ab und zeigt die Begrüssungsanimation bzw. das Begrüssungsbild."""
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
    max_duration_sec: float = 4.0,
    size: tuple[int, int] = (520, 360),
    fps: int = 60,
) -> None:
    """Zeigt Logo im Titel und das Welcome-GIF darunter über pygame.time.Clock."""
    welcome_sound = _load_sound_safely(WELCOME_SOUND_PATH, "WELCOME")
    _play_sound_safely(welcome_sound, "WELCOME")

    pygame.init()
    screen = pygame.display.set_mode(size)
    pygame.display.set_caption("Willkommen beim off Mathe-Rätsel")
    font_title = pygame.font.Font(None, 34)
    frames = _load_gif_frames(WELCOME_PATH, size[0] - 40, size[1] - 90)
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
        _draw_title_with_logo(screen, "Mathe-Rätsel", font_title, center_y=36)
        frame_surf = frames[frame_index][0]
        screen.blit(frame_surf, frame_surf.get_rect(center=(size[0] // 2, 215)))
        pygame.display.flip()

        if elapsed_total_ms >= max_duration_ms:
            running = False

    pygame.display.quit()


def play_guess_the_number(
    min_zahl: int = 1,
    max_zahl: int = 50,
    max_versuche: int = 7,
) -> int:
    """Startet das Zahlenraten-Spiel, spielt End-Sounds ab und gibt Punkte zurück."""
    show_welcome_screen(
        min_zahl=min_zahl,
        max_zahl=max_zahl,
        max_versuche=max_versuche,
    )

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
        if versuche == 5:
            uebrig = max_versuche - versuche
            print(f"Beeile dich, du hast nur noch {uebrig} übrig")
            _show_outcome_media(
                title="Streng dich an!",
                subtitle=f"Du hast bereits {versuche} Versuche verbraucht.",
                gif_path=HURRY_PATH,
                duration_ms=5000,
            )

    if versuche == max_versuche:
        print(f"Leider keine Versuche mehr! Die gesuchte Zahl war {geheimzahl}.\n")
        _play_sound_safely(gameover_sound, "GAMEOVER")
        _show_outcome_media(
            title="Game Over!",
            subtitle=f"Die gesuchte Zahl wäre {geheimzahl} gewesen.",
            gif_path=GAME_OVER_PATH,
            static_path=LOST_IMAGE_PATH,
            duration_ms=3200,
        )
        return 0

    return 0


def guess_the_number() -> int:
    """Alias-Funktion, falls ein Launcher nach guess_the_number() (1–50) sucht."""
    return play_guess_the_number(min_zahl=1, max_zahl=50, max_versuche=7)



def zahlenraten(punkte: int = 0, zeitlimit_sek: float = ZEITLIMIT_SEK) -> int:
    print("Willkommen beim offiziellen Mathe-Rätsel (Schwierigkeitsstufe: Schwer)!\n")
    show_welcome_animation()

    win_sound = _load_sound_safely(WIN_SOUND_PATH, "WIN")
    gameover_sound = _load_sound_safely(GAMEOVER_SOUND_PATH, "GAMEOVER")
    draw_sound = _load_sound_safely(DRAW_SOUND_PATH, "DRAW")

    gesamtstart = time.perf_counter()
    operatoren = list(ZAHL_BEREICHE.keys())
    faktor = 1.0

    for i in range(RUNDEN):
        frage, loesung = _erzeuge_aufgabe(i, faktor, operatoren)
        limit_fuer_runde = max(6.0, zeitlimit_sek - i * 1.0)

        aufgaben_start = time.perf_counter()
        while True:
            eingabe = input(
                f"Aufgabe {i + 1}/{RUNDEN} (Limit: {limit_fuer_runde:.0f}s): Was ist {frage}? "
            ).strip()
            try:
                antwort = int(eingabe)
                break
            except ValueError:
                print("Bitte eine gültige Ganzzahl eingeben.")

        aufgaben_sek = time.perf_counter() - aufgaben_start
        zu_langsam = aufgaben_sek > limit_fuer_runde

        if antwort == loesung and not zu_langsam:
            print(f"Richtig & rechtzeitig! ({aufgaben_sek:.1f} s)\n")
            punkte += 1
            faktor = min(2.2, faktor + (0.2 if aufgaben_sek < limit_fuer_runde * 0.6 else 0.1))
        elif antwort == loesung and zu_langsam:
            print(
                f"Richtig gerechnet, aber zu langsam ({aufgaben_sek:.1f} s > {limit_fuer_runde:.0f} s) – 0 Punkte!\n"
            )
            faktor = max(0.85, faktor - 0.05)
        else:
            print(f"Falsch! Richtige Antwort: {loesung} ({aufgaben_sek:.1f} s)\n")
            faktor = max(0.85, faktor - 0.15)

    gesamtzeit_sek = time.perf_counter() - gesamtstart
    print(
        f"Fertig! Du hast {punkte} von {RUNDEN} Punkten in {gesamtzeit_sek:.1f} Sekunden erreicht."
    )
    if punkte >= RUNDEN:
        _play_sound_safely(win_sound, "WIN")
    elif punkte == 0:
        _play_sound_safely(gameover_sound, "GAMEOVER")
    else:
        _play_sound_safely(draw_sound, "DRAW")
    return punkte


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




if __name__ == "__main__":
    zahlenraten()