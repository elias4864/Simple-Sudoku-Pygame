import math
import random
import threading
import time
from pathlib import Path

try:
    from PIL import Image, ImageSequence
except ImportError:
    Image = None
    ImageSequence = None

try:
    import pygame
except ImportError:
    pygame = None

RUNDEN = 10
ZEITLIMIT_SEK = 15.0  # Basis-Zeitlimit in Sekunden für Runde 1
MATH_DIR = Path(__file__).resolve().parent
SRC_DIR = MATH_DIR.parent

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent.parent  # C:\Users\elias\Sudoku

# Obergrenzen und Steigerung pro Runde für schwierigere Zufallszahlen
ZAHL_BEREICHE = {
    "+": {"min": 25, "basis_max": 250, "steigerung_pro_runde": 120},
    "-": {"min": 25, "basis_max": 250, "steigerung_pro_runde": 120},
    "*": {"min": 12, "basis_max": 35, "steigerung_pro_runde": 10},
    "/": {"min": 20, "basis_max": 40, "steigerung_pro_runde": 20},
    "//": {"min": 25, "basis_max": 180, "steigerung_pro_runde": 60},
    "**": {"min": 2, "basis_max": 10, "steigerung_pro_runde": 2},
    "%": {"min": 15, "basis_max": 120, "steigerung_pro_runde": 40},
    "√": {"min": 4, "basis_max": 15, "steigerung_pro_runde": 5},
}

MATHE_WITZE = [
    "Warum hat das Mathebuch geweint? Weil es zu viele Probleme hatte.",
    "Was sagt die Null zur Acht? „Schöner Gürtel!“",
    "Warum ist 6 vor 7 weggelaufen? Weil 7, 8, 9!",
    "Treffen sich zwei Geraden. Sagt die eine: „Wir sehen uns im Unendlichen.“",
    "Was ist das Lieblingstier von Mathematikern? Der Pi-thon.",
    "Warum war der Bruch so gestresst? Er wusste nicht, ob er oben oder unten bleiben soll.",
    "Was macht ein Mathematiker im Garten? Wurzeln ziehen.",
    "„Ich habe heute 0 Aufgaben falsch gerechnet.“ – „Stark!“ – „Es gab auch nur 0.“",
    "Warum mögen Taschenrechner keine Geheimnisse? Sie zählen immer alles zusammen.",
    "Was ist ein Keks unter einem Baum? Ein Krümel-Monster im Schatten – nein, ein schattiges Plätzchen!",
]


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
GAMEOVER_IMAGE_PATH = _find_asset("Game Over.gif", ("*game over*.gif", "*gameover*.gif", "*gameover*.jpg", "*gameover*.png"),)
DRAW_IMAGE_PATH = _find_asset(
    "Draw.gif",
    ("*draw*.gif", "*draw*.jpg", "*draw*.png", "*tie*.gif", "*tie*.jpg", "*tie*.png"),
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
WELCOME_SOUND_PATH = _find_asset(
    "welcome.mp3",
    ("*welcome*.mp3", "*welcome*.wav", "*intro*.mp3", "*intro*.wav"),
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



MATH_IMAGE_PATH = _find_asset(
    "Mathtasks.webp",
    ("*math-tasks*.webp","*mathtasks*.png"),
)


def _round_surface(surface, radius: int = 16):
    if pygame is None or radius <= 0:
        return surface
    mask = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=radius)
    rounded = surface.copy()
    rounded.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    return rounded




def _berechne_loesung(zahl1, zahl2, operator):
    if operator == "+":
        return zahl1 + zahl2
    if operator == "-":
        return zahl1 - zahl2
    if operator == "*":
        return zahl1 * zahl2
    if operator == "/":
        if zahl2 == 0:
            raise ZeroDivisionError("Division durch 0 ist nicht erlaubt.")
        return zahl1 / zahl2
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
    if operator == "√":
        if zahl1 < 0:
            raise ValueError("Wurzel aus negativen Zahlen ist nicht erlaubt.")
        return math.sqrt(zahl1)
    raise ValueError(f"Unbekannter Operator: {operator}")


def _erzeuge_aufgabe(runde: int, faktor: float, operatoren: list[str]) -> tuple[str, int]:
    """Erzeugt eine klassische Aufgabe oder eine anspruchsvolle Kettenaufgabe mit lösbarer positiver Antwort."""
    schwere_ops = [op for op in operatoren if op in ("%", "//", "**")]

    if runde >= 2 and random.random() < 0.45:
        a = random.randint(max(2, int(12 * faktor)), max(15, int(45 * faktor)))
        b = random.randint(max(2, int(6 * faktor)), max(10, int(25 * faktor)))
        c = random.randint(2, max(3, int(8 + faktor * 2)))
        variante = random.choice([1, 2, 3, 4, 5])

        if variante == 1:
            summe_mal_c = (a + b) * c
            d = random.randint(1, max(1, summe_mal_c - 1))
            frage = f"({a} + {b}) * {c} - {d}"
            loesung = summe_mal_c - d
        elif variante == 2:
            produkt_plus_b = a * c + b
            d = random.randint(1, max(1, produkt_plus_b - 1))
            frage = f"{a} * {c} + {b} - {d}"
            loesung = produkt_plus_b - d
        elif variante == 3:
            divisor = random.randint(2, 9)
            quotient = random.randint(8, max(10, int(25 * faktor)))
            produkt = divisor * quotient
            frage = f"{produkt} / {divisor} + {b} * {c}"
            loesung = quotient + b * c
        elif variante == 4:
            basis = random.randint(2, min(7, 3 + runde))
            exponent = random.randint(2, 4)
            mod_divisor = random.randint(5, 19)
            basis_wert = basis ** exponent
            a_angepasst = a
            if ((basis_wert + a_angepasst) % mod_divisor) == 0:
                a_angepasst += 1
            frage = f"({basis} ** {exponent} + {a_angepasst}) % {mod_divisor}"
            loesung = (basis_wert + a_angepasst) % mod_divisor
        else:
            floor_div = random.randint(3, 12)
            quotient = random.randint(8, max(12, int(50 * faktor)))
            rest = random.randint(0, floor_div - 1)
            dividend = quotient * floor_div + rest
            frage = f"{dividend} // {floor_div} + {b}"
            loesung = quotient + b

        return frage, max(1, loesung)

    if runde >= 1 and schwere_ops and random.random() < 0.55:
        operator = random.choice(schwere_ops)
    else:
        operator = random.choice(operatoren)

    cfg = ZAHL_BEREICHE[operator]
    obergrenze = int((cfg["min"] + cfg["basis_max"] + runde * cfg["steigerung_pro_runde"]) * faktor)
    obergrenze = max(cfg["min"] + 5, obergrenze)

    if operator == "/":
        zahl2 = random.randint(max(2, cfg["min"] // 2), max(10, obergrenze // 3))
        loesung = random.randint(max(5, cfg["min"] // 2), max(15, obergrenze // 2))
        zahl1 = loesung * zahl2
        return f"{zahl1} / {zahl2}", loesung

    if operator == "//":
        zahl2 = random.randint(2, max(6, obergrenze // 6))
        quotient = random.randint(1, max(4, obergrenze // max(2, zahl2)))
        rest = random.randint(0, zahl2 - 1)
        zahl1 = quotient * zahl2 + rest
        return f"{zahl1} // {zahl2}", max(1, quotient)

    if operator == "%":
        zahl2 = random.randint(3, max(12, obergrenze // 5))
        rest = random.randint(1, zahl2 - 1)
        vielfaches = random.randint(1, max(3, obergrenze // max(3, zahl2)))
        zahl1 = vielfaches * zahl2 + rest
        return f"{zahl1} % {zahl2}", rest

    if operator == "**":
        basis = random.randint(cfg["min"], min(12, cfg["min"] + runde + 2))
        exponent = random.randint(2, 4 if runde >= 2 else 3)
        return f"{basis} ** {exponent}", _berechne_loesung(basis, exponent, operator)

    if operator == "-":
        zahl1 = random.randint(cfg["min"] + 5, max(cfg["min"] + 10, obergrenze))
        zahl2 = random.randint(cfg["min"], max(cfg["min"] + 1, zahl1 - 1))
        return f"{zahl1} - {zahl2}", zahl1 - zahl2

    zahl1 = random.randint(cfg["min"], obergrenze)
    zahl2 = random.randint(cfg["min"], obergrenze)
    return f"{zahl1} {operator} {zahl2}", _berechne_loesung(zahl1, zahl2, operator)


def _naechster_witz(verwendete: set[int]) -> str:
    """Gibt einen zufälligen Mathe-Witz zurück (möglichst ohne Wiederholung)."""
    if len(verwendete) >= len(MATHE_WITZE):
        verwendete.clear()
    auswahl = [i for i in range(len(MATHE_WITZE)) if i not in verwendete]
    idx = random.choice(auswahl)
    verwendete.add(idx)
    return MATHE_WITZE[idx]


def _load_win_image():
    if pygame is None or not WIN_IMAGE_PATH.exists():
        return None
    try:
        img = pygame.image.load(str(WIN_IMAGE_PATH)).convert_alpha()
        return pygame.transform.scale(img, (400, 300))
    except pygame.error:
        return None


def _load_animated_gif(gif_path: Path, size: tuple[int, int] = (520, 320)):
    """Lädt alle Frames eines GIFs inklusive Dauer in ms. Fallback auf Einzelbild falls nötig."""
    if pygame is None or not gif_path.exists():
        return []

    has_display = pygame.display.get_surface() is not None

    if Image is not None and ImageSequence is not None:
        try:
            frames = []
            with Image.open(str(gif_path)) as pil_img:
                base_duration = int(pil_img.info.get("duration", 80))
                for frame in ImageSequence.Iterator(pil_img):
                    rgba = frame.convert("RGBA").resize(size, Image.Resampling.LANCZOS)
                    surf = pygame.image.frombuffer(rgba.tobytes(), rgba.size, "RGBA")
                    if has_display:
                        surf = surf.convert_alpha()
                    dur_ms = int(frame.info.get("duration", base_duration))
                    frames.append((_round_surface(surf, radius=16), max(20, dur_ms)))
            if frames:
                return frames
        except (OSError, ValueError, AttributeError) as exc:
            print(f"GIF konnte mit Pillow nicht geladen werden ({gif_path}): {exc}")

    try:
        single = pygame.image.load(str(gif_path))
        if has_display:
            single = single.convert_alpha()
        scaled = pygame.transform.smoothscale(single, size)
        return [(_round_surface(scaled, radius=16), 100)]
    except pygame.error:
        return []


def _ensure_mixer() -> bool:
    if pygame is None:
        return False
    if pygame.mixer.get_init() is not None:
        return True
    try:
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.mixer.init()
        return pygame.mixer.get_init() is not None
    except pygame.error:
        try:
            pygame.mixer.quit()
            pygame.mixer.init()
            return pygame.mixer.get_init() is not None
        except pygame.error as exc:
            print(f"Sound-Mixer konnte nicht initialisiert werden: {exc}")
            return False


def _play_sound_file(sound_path: Path, volume: float = 1.0, wait_sec: float = 0.0) -> bool:
    """Spielt eine Sounddatei über pygame.mixer ab (mit Fallback zwischen music und Sound)."""
    if not sound_path.exists():
        print(f"Sounddatei nicht gefunden: {sound_path}")
        return False
    if not _ensure_mixer():
        return False

    clamped_vol = max(0.0, min(1.0, volume))
    played = False

    try:
        pygame.mixer.music.load(str(sound_path))
        pygame.mixer.music.set_volume(clamped_vol)
        pygame.mixer.music.play()
        played = True
    except pygame.error:
        played = False

    if not played:
        try:
            sound = pygame.mixer.Sound(str(sound_path))
            sound.set_volume(clamped_vol)
            sound.play()
            played = True
        except pygame.error as exc:
            print(f"Sound konnte nicht abgespielt werden ({sound_path}): {exc}")
            return False

    if wait_sec > 0:
        time.sleep(wait_sec)
    return True


def play_welcome_sound(volume: float = 1.0, wait_sec: float = 0.2) -> bool:
    return _play_sound_file(WELCOME_SOUND_PATH, volume=volume, wait_sec=wait_sec)


def play_win_sound(volume: float = 1.0) -> bool:
    return _play_sound_file(WIN_SOUND_PATH, volume=volume)


def play_gameover_sound(volume: float = 1.0) -> bool:
    return _play_sound_file(GAMEOVER_SOUND_PATH, volume=volume)


def play_draw_sound(volume: float = 1.0) -> bool:
    return _play_sound_file(DRAW_SOUND_PATH, volume=volume)


def _show_end_animation(
    title: str,
    frames: list[tuple],
    max_duration_sec: float = 3.5,
    fps: int = 60,
) -> None:
    if pygame is None or not frames:
        return

    pygame.init()
    size = frames[0][0].get_size()
    screen = pygame.display.set_mode(size)
    pygame.display.set_caption(title)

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

def show_welcome_animation(
    max_duration_sec: float = 4.0,
    size: tuple[int, int] = (520, 320),
    fps: int = 60,
) -> None:
    """Zeigt das Welcome-GIF über ein pygame.time.Clock-gesteuertes Fenster an."""
    if pygame is None:
        return

    pygame.init()
    _ensure_mixer()
    play_welcome_sound(wait_sec=0.0)

    screen = pygame.display.set_mode(size)
    pygame.display.set_caption("Willkommen beim Mathe-Rätsel")
    if MATH_IMAGE_PATH.exists():
        try:
            icon = pygame.image.load(str(MATH_IMAGE_PATH))
            pygame.display.set_icon(pygame.transform.smoothscale(icon, (32, 32)))
        except pygame.error:
            pass

    _load_animated_gif(MATH_IMAGE_PATH,size=size)
    frames = _load_animated_gif(WELCOME_PATH, size=size)
    if not frames:
        pygame.display.quit()
        return

    clock: pygame.time.Clock = pygame.time.Clock()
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


def _eingabe_mit_zeitlimit(prompt: str, limit_sek: float) -> tuple[str | None, float]:
    """Liest eine Konsoleneingabe mit aktivem Zeitlimit und gibt (eingabe, dauer_sek) zurück."""
    ergebnis: list[str] = []
    start = time.perf_counter()

    def _lese():
        try:
            ergebnis.append(input(prompt).strip())
        except EOFError:
            pass

    thread = threading.Thread(target=_lese, daemon=True)
    thread.start()
    thread.join(timeout=limit_sek)
    dauer = time.perf_counter() - start

    if thread.is_alive() or not ergebnis:
        return None, dauer
    return ergebnis[0], dauer


def zahlenraten(punkte: int = 0, zeitlimit_sek: float = ZEITLIMIT_SEK) -> int:
    print("Willkommen beim offiziellen Mathe-Rätsel (Schwierigkeitsstufe: Schwer)!\n")
    show_welcome_animation()

    gesamtstart = time.perf_counter()
    operatoren = list(ZAHL_BEREICHE.keys())
    faktor = 1.2
    antwortzeiten: list[float] = []
    start_punkte = punkte
    verwendete_witze: set[int] = set()

    for i in range(RUNDEN):
        frage, loesung = _erzeuge_aufgabe(i, faktor, operatoren)
        limit_fuer_runde = max(6.0, zeitlimit_sek - i * 1.0)
        prompt = f"Aufgabe {i + 1}/{RUNDEN} (Limit: {limit_fuer_runde:.0f}s): Was ist {frage}? "

        while True:
            eingabe, aufgaben_sek = _eingabe_mit_zeitlimit(prompt, limit_fuer_runde)
            if eingabe is None:
                print(
                    f"\nZeit abgelaufen! ({aufgaben_sek:.1f} s > {limit_fuer_runde:.0f} s) – "
                    f"Richtige Antwort war: {loesung}"
                )
                print(f"Witz zur Aufmunterung: {_naechster_witz(verwendete_witze)}\n")
                faktor = max(0.85, faktor - 0.1)
                antwortzeiten.append(aufgaben_sek)
                break

            try:
                antwort = int(eingabe)
            except ValueError:
                restzeit = max(0.0, limit_fuer_runde - aufgaben_sek)
                if restzeit <= 0.2:
                    print(f"Zeit abgelaufen! Richtige Antwort war: {loesung}\n")
                    faktor = max(0.85, faktor - 0.1)
                    antwortzeiten.append(aufgaben_sek)
                    break
                print(f"Bitte eine gültige Ganzzahl eingeben (noch {restzeit:.1f}s).")
                prompt = f"Erneut eingeben ({restzeit:.1f}s übrig): Was ist {frage}? "
                continue

            if antwort <= 0:
                restzeit = max(0.0, limit_fuer_runde - aufgaben_sek)
                if restzeit <= 0.2:
                    print(f"Zeit abgelaufen! Richtige Antwort war: {loesung}\n")
                    faktor = max(0.85, faktor - 0.1)
                    antwortzeiten.append(aufgaben_sek)
                    break
                print(f"Bitte gib eine positive Zahl größer als 0 ein (noch {restzeit:.1f}s).")
                prompt = f" Bitte eine Positive Zahl eingeben ({restzeit:.1f}s übrig): Was ist {frage}? "
                continue

            antwortzeiten.append(aufgaben_sek)
            zu_langsam = aufgaben_sek > limit_fuer_runde

            if antwort == loesung and not zu_langsam:
                print(f"Richtig & rechtzeitig! ({aufgaben_sek:.1f} s)")
                punkte += 1
                faktor = min(2.2, faktor + (0.2 if aufgaben_sek < limit_fuer_runde * 0.6 else 0.1))
                if random.random() < 0.4:
                    print(f"Mathe-Witz: {_naechster_witz(verwendete_witze)}")
                print()
            elif antwort == loesung and zu_langsam:
                print(
                    f"Richtig gerechnet, aber zu langsam ({aufgaben_sek:.1f} s > {limit_fuer_runde:.0f} s) – 0 Punkte!\n"
                )
                faktor = max(0.85, faktor - 0.05)
            else:
                print(f"Falsch! Richtige Antwort: {loesung} ({aufgaben_sek:.1f} s)")
                print(f"Mathe-Witz: {_naechster_witz(verwendete_witze)}\n")
                faktor = max(0.85, faktor - 0.15)
            break

    gesamtzeit_sek = time.perf_counter() - gesamtstart
    schnitt_sek = sum(antwortzeiten) / len(antwortzeiten) if antwortzeiten else 0.0
    erzielte_punkte = punkte - start_punkte

    print(
        f"Fertig! Du hast {punkte} Punkte ({erzielte_punkte} in dieser Runde) bei {RUNDEN} Aufgaben "
        f"in {gesamtzeit_sek:.1f} Sekunden erreicht (Ø {schnitt_sek:.1f} s/Aufgabe, Endfaktor: {faktor:.2f})."
    )
    print(f"Abschluss-Witz: {_naechster_witz(verwendete_witze)}")

    if punkte >= RUNDEN:
        play_win_sound()
        win_frames = _load_animated_gif(WIN_IMAGE_PATH, size=(520, 320))
        _show_end_animation(" Du hast gewonnen Gewonnen!", win_frames)

    elif punkte == 0:
        play_gameover_sound()
        gameover_source = (
            GAMEOVER_IMAGE_PATH if GAMEOVER_IMAGE_PATH.exists() else LOST_IMAGE_PATH
        )
        gameover_frames = _load_animated_gif(gameover_source, size=(300, 300))
        _show_end_animation("Game Over", gameover_frames)

    elif punkte == 5:
        play_draw_sound()
        draw_source = DRAW_IMAGE_PATH if DRAW_IMAGE_PATH.exists() else MATH_IMAGE_PATH
        draw_frames = _load_animated_gif(draw_source, size=(300, 300))
        _show_end_animation("Unentschieden", draw_frames)
    return punkte


if __name__ == "__main__":
    zahlenraten()