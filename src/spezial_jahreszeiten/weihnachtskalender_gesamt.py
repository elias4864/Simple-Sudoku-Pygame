import json
import math
import random
import time
from datetime import date, datetime
from pathlib import Path

import numpy as np
from moviepy.audio.io.AudioFileClip import AudioFileClip
from moviepy.video.VideoClip import VideoClip
from PIL import Image, ImageDraw, ImageFont

from art_pictures_and_more.art import ASCII_MOTIVE, ASCII_SDCII

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent.parent
DATEI = ROOT_DIR / "tueren.json"
FORTSCHRITT_DATEI = BASE_DIR / "kalender_fortschritt.json"
ABSCHLUSS_VIDEO_PFAD = ROOT_DIR / "abschluss.mp4"
ASSET_DIR = ROOT_DIR / "assets"
ABSCHLUSS_BILD_PFAD = ASSET_DIR / "images" / "Weihnachten.jpg"
GLOCKEN_SOUND_PFAD = ASSET_DIR / "sounds" / "emand_edroff-victory-bell-success-fanfare-576275.mp3"
TUEREN_VIDEO_ORDNER = ROOT_DIR / "videos"
TUEREN_BILD_ORDNER = ROOT_DIR / "bilder"
WEIHNACHTSBILD = ASSET_DIR / "images" / "Weihnachtskalender.webp"
WINTERBILD = ASSET_DIR / "images" / "Winter.jpg"

KALENDER_SOUNDS: list[Path] = sorted((ASSET_DIR / "sounds").glob("*.mp3"))

STANDARD_TUEREN: dict[str, dict[str, str]] = {
    str(tag): {
        "titel": f"Türchen {tag} ✨",
        "text": f"Überraschung an Tag {tag}: Frohe Weihnachtszeit!",
    }
    for tag in range(1, 25)
}


def erstelle_tuerchen_bild(
    tag: int,
    titel: str = "",
    pfad: Path | str | None = None,
    geoeffnet_anzahl: int = 0,
    breite: int = 1280,
    hoehe: int = 720,
) -> Path:
    """Erstellt für einen bestimmten Tag (1–24) ein eigenes Bild."""
    if not 1 <= tag <= 24:
        raise ValueError("Tag muss zwischen 1 und 24 liegen.")

    TUEREN_BILD_ORDNER.mkdir(parents=True, exist_ok=True)
    ziel = Path(pfad) if pfad is not None else (TUEREN_BILD_ORDNER / f"tuerchen_{tag:02d}.png")

    bild_array = _erstelle_hintergrundbild(
        breite=breite,
        hoehe=hoehe,
        geoeffnet_anzahl=geoeffnet_anzahl,
        tag=tag,
        titel=titel or f"Türchen {tag}",
    )
    bild = Image.fromarray(bild_array, mode="RGB")
    bild.save(ziel)
    print(f"🖼️ Bild für das {tag}. Türchen erstellt: {ziel}")
    return ziel


def erstelle_alle_24_bilder(
    tueren_pfad: Path = DATEI,
    ziel_ordner: Path = TUEREN_BILD_ORDNER,
) -> list[Path]:
    """Erzeugt für alle 24 Tage jeweils ein eigenes Bild."""
    ziel_ordner.mkdir(parents=True, exist_ok=True)
    tueren = lade_tueren(tueren_pfad)
    erstellte_dateien: list[Path] = []

    for tag in range(1, 25):
        eintrag = tueren.get(str(tag), {})
        titel = eintrag.get("titel", f"Türchen {tag}")
        datei_pfad = ziel_ordner / f"tuerchen_{tag:02d}.png"
        erstelle_tuerchen_bild(
            tag=tag,
            titel=titel,
            pfad=datei_pfad,
            geoeffnet_anzahl=tag,
        )
        erstellte_dateien.append(datei_pfad)

    print(f"✅ Fertig: {len(erstellte_dateien)} Bilder in '{ziel_ordner}' gespeichert.")
    return erstellte_dateien


def _sound_fuer_tag(tag: int | None = None) -> Path | None:
    """Wählt einen passenden Sound für ein Türchen oder das Abschlussvideo."""
    vorhandene = [p for p in KALENDER_SOUNDS if p.exists()]
    if not vorhandene:
        return None
    if tag is None:
        return GLOCKEN_SOUND_PFAD if GLOCKEN_SOUND_PFAD.exists() else vorhandene[0]
    return vorhandene[(tag - 1) % len(vorhandene)]


def _lade_schrift(groesse: int):
    """Lädt Arial (oder Standard-Font als Fallback)."""
    try:
        return ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", size=groesse)
    except OSError:
        return ImageFont.load_default()


def _zeichne_zentrierten_text(
    zeichner: ImageDraw.ImageDraw,
    breite: int,
    y: int,
    text: str,
    schrift,
    farbe: tuple[int, int, int],
) -> None:
    """Zeichnet Text horizontal zentriert bei Höhe y."""
    bbox = zeichner.textbbox((0, 0), text, font=schrift)
    text_breite = bbox[2] - bbox[0]
    x = (breite - text_breite) // 2
    zeichner.text((x, y), text, fill=farbe, font=schrift)


def _erstelle_hintergrundbild(
    breite: int,
    hoehe: int,
    geoeffnet_anzahl: int,
    tag: int | None = None,
    titel: str | None = None,
) -> np.ndarray:
    """Erstellt einen weihnachtlichen Nachthimmel mit Sternen, Baum und Text."""
    y_norm = np.linspace(0.0, 1.0, hoehe, dtype=np.float32)[:, None, None]
    # Vier winterliche Farbwelten wechseln je nach Türchen.
    farbwelten = [
        ([10, 22, 52], [28, 62, 108]),       # Sternennacht
        ([65, 18, 42], [150, 58, 65]),       # Weihnachtsrot
        ([8, 48, 55], [28, 112, 100]),       # Tannengrün
        ([48, 34, 75], [112, 86, 145]),      # Zauberwinter
    ]
    oben_rgb, unten_rgb = farbwelten[((tag or 1) - 1) % len(farbwelten)]
    oben = np.array(oben_rgb, dtype=np.float32)
    unten = np.array(unten_rgb, dtype=np.float32)
    himmel = (oben * (1.0 - y_norm) + unten * y_norm).astype(np.uint8)
    himmel = np.broadcast_to(himmel, (hoehe, breite, 3)).copy()

    bild = Image.fromarray(himmel, mode="RGB")
    zeichner = ImageDraw.Draw(bild)

    # Schneeboden
    zeichner.rectangle([0, hoehe - 80, breite, hoehe], fill=(230, 240, 255))

    # Pro Tag leicht variierender Sternenhimmel und Baumposition
    seed = 2412 + (tag or 0)
    rng = random.Random(seed)
    stern_anzahl = 35 + ((tag or 0) % 25)
    for _ in range(stern_anzahl):
        sx = rng.randint(20, breite - 20)
        sy = rng.randint(20, hoehe // 2)
        r = rng.randint(1, 3)
        zeichner.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 245, 190))

    # Tannenbaum-Silhouette
    baum_x = rng.randint(140, 240)
    zeichner.rectangle([baum_x - 16, hoehe - 135, baum_x + 16, hoehe - 80], fill=(95, 58, 32))
    for stufe, (oben_y, halbbreite, hoehe_d) in enumerate(
        [(310, 55, 110), (390, 80, 125), (485, 105, 145)]
    ):
        zeichner.polygon(
            [
                (baum_x, oben_y),
                (baum_x - halbbreite, oben_y + hoehe_d),
                (baum_x + halbbreite, oben_y + hoehe_d),
            ],
            fill=(22, 105 + stufe * 10, 52),
        )
    zeichner.ellipse([baum_x - 10, 292, baum_x + 10, 312], fill=(255, 220, 70))

    titel_schrift = _lade_schrift(64)
    unter_schrift = _lade_schrift(34)

    hauptzeile = f"Türchen {tag}: {titel}" if tag is not None and titel else "Frohe Weihnachten alle zusammen!"
    _zeichne_zentrierten_text(zeichner, breite, 230, hauptzeile, titel_schrift, (255, 255, 255))

    untertitel = (
        f"Geöffnet: {geoeffnet_anzahl}/24 Türchen"
        if geoeffnet_anzahl > 0
        else "Eine schöne und besinnliche Adventszeit!"
    )
    _zeichne_zentrierten_text(zeichner, breite, 330, untertitel, unter_schrift, (255, 230, 150))

    return np.array(bild)


def _schreibe_schneefall_mp4(
    ziel: Path,
    basis_frame: np.ndarray,
    seed: int,
    dauer_sekunden: float = 4.0,
    sound_pfad: Path | None = None,
) -> Path:
    """Rendert ein Schneefall-MP4 optional mit Audiospur."""
    breite, hoehe = basis_frame.shape[1], basis_frame.shape[0]
    rng = random.Random(seed)
    flocken = [
        {
            "x": rng.uniform(0, breite),
            "y0": rng.uniform(0, hoehe),
            "speed_y": rng.uniform(75.0, 165.0),
            "phase": rng.uniform(0, 2 * math.pi),
            "amp": rng.uniform(8.0, 22.0),
            "size": rng.randint(2, 5),
        }
        for _ in range(90)
    ]

    def make_frame(t: float) -> np.ndarray:
        frame = basis_frame.copy()
        for f in flocken:
            fy = int((f["y0"] + f["speed_y"] * t) % hoehe)
            fx = int((f["x"] + math.sin(t * 2.2 + f["phase"]) * f["amp"]) % breite)
            s = f["size"]
            y1, y2 = max(0, fy - s), min(hoehe, fy + s)
            x1, x2 = max(0, fx - s), min(breite, fx + s)
            frame[y1:y2, x1:x2] = 255
        return frame

    video_clip = VideoClip(make_frame, duration=dauer_sekunden)
    audio_clip = None

    try:
        if sound_pfad is not None and sound_pfad.exists():
            audio_clip = AudioFileClip(str(sound_pfad))
            clip_dauer = min(dauer_sekunden, audio_clip.duration)
            audio_clip = audio_clip.subclipped(0, clip_dauer)
            video_clip = video_clip.with_audio(audio_clip)

        video_clip.write_videofile(str(ziel), fps=24, logger=None)
    finally:
        if audio_clip is not None:
            audio_clip.close()
        video_clip.close()

    return ziel


def erstelle_tuerchen_mp4(
    tag: int,
    titel: str = "",
    pfad: Path | str | None = None,
    geoeffnet_anzahl: int = 0,
    dauer_sekunden: float = 4.0,
) -> Path:
    """Rendert für ein einzelnes Türchen ein MP4-Video inklusive Sound."""
    TUEREN_VIDEO_ORDNER.mkdir(parents=True, exist_ok=True)
    ziel = Path(pfad) if pfad is not None else (TUEREN_VIDEO_ORDNER / f"tuerchen_{tag:02d}.mp4")
    basis_frame = _erstelle_hintergrundbild(
        1280,
        720,
        geoeffnet_anzahl=geoeffnet_anzahl,
        tag=tag,
        titel=titel,
    )
    sound_pfad = _sound_fuer_tag(tag)
    _schreibe_schneefall_mp4(
        ziel=ziel,
        basis_frame=basis_frame,
        seed=1224 + tag,
        dauer_sekunden=dauer_sekunden,
        sound_pfad=sound_pfad,
    )
    print(f"🎬 MP4 für Türchen {tag} erstellt: {ziel}")
    return ziel


def erstelle_abschluss_mp4(
    pfad: Path | str = ABSCHLUSS_VIDEO_PFAD,
    geoeffnet_anzahl: int = 0,
    dauer_sekunden: float = 4.0,
) -> Path:
    """Rendert ein animiertes Schneefall-Abschlussvideo mit optionaler Weihnachtsmusik."""
    ziel = Path(pfad)
    basis_frame = _erstelle_hintergrundbild(1280, 720, geoeffnet_anzahl)
    sound_pfad = _sound_fuer_tag(None)
    _schreibe_schneefall_mp4(
        ziel=ziel,
        basis_frame=basis_frame,
        seed=1224,
        dauer_sekunden=dauer_sekunden,
        sound_pfad=sound_pfad,
    )
    print(f"✨ Abschluss-Video erstellt: {ziel}")
    return ziel


def abschlussbild(pfad: Path = ABSCHLUSS_BILD_PFAD, geoeffnet_anzahl: int = 0) -> Path:
    """Erstellt und speichert das weihnachtliche Abschlussbild."""
    pfad.parent.mkdir(parents=True, exist_ok=True)
    bild_array = _erstelle_hintergrundbild(800, 450, geoeffnet_anzahl)
    bild = Image.fromarray(bild_array, mode="RGB")
    bild.save(pfad)
    print(f"🖼️ Abschlussbild gespeichert unter: {pfad}")
    return pfad


def zeige_weihnachtskalender_bild(pfad: Path = WEIHNACHTSBILD) -> bool:
    """Öffnet das Weihnachtskalender-Bild, falls vorhanden."""
    if not pfad.exists():
        print(f"Hinweis: Kein Weihnachtskalender-Bild unter {pfad} gefunden.")
        return False
    try:
        with Image.open(pfad) as img:
            img.show()
        print(f"🎄 Weihnachtskalender-Bild wurde geöffnet: {pfad}")
        return True
    except (OSError, AttributeError) as err:
        print(f"Fehler beim Öffnen von {pfad}: {err}")
        return False


def spiele_glockensound(tag: int | None = None) -> None:
    """Spielt beim Öffnen eines Türchens einen Sound ab (falls verfügbar)."""
    sound_pfad = _sound_fuer_tag(tag)
    if sound_pfad is None or not sound_pfad.exists():
        return
    try:
        import pygame

        if not pygame.mixer.get_init():
            pygame.mixer.init()
        sound = pygame.mixer.Sound(str(sound_pfad))
        sound.set_volume(0.6)
        sound.play()
    except (OSError, pygame.error) as err:
        print(f"Hinweis: Weihnachts-Sound konnte nicht abgespielt werden: {err}")


def lade_tueren(pfad: Path = DATEI) -> dict[str, dict[str, str]]:
    """Lädt die Türchen-Inhalte aus JSON und unterstützt sowohl Strings als auch Dicts."""
    if not pfad.exists():
        pfad.write_text(
            json.dumps(STANDARD_TUEREN, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return {k: dict(v) for k, v in STANDARD_TUEREN.items()}

    try:
        daten = json.loads(pfad.read_text(encoding="utf-8"))
        if isinstance(daten, dict):
            normalisiert: dict[str, dict[str, str]] = {}
            for k, v in daten.items():
                key = str(k)
                if isinstance(v, dict):
                    normalisiert[key] = {str(sk): str(sv) for sk, sv in v.items()}
                else:
                    normalisiert[key] = {"titel": f"Türchen {key}", "text": str(v)}
            return normalisiert
    except json.JSONDecodeError:
        print("Warnung: 'tueren.json' ist ungültig. Nutze Standard-Türchen.")

    return {k: dict(v) for k, v in STANDARD_TUEREN.items()}


def lade_fortschritt(pfad: Path = FORTSCHRITT_DATEI, heute: date | None = None) -> list[int]:
    """Lädt bereits geöffnete Türchen des aktuellen Jahres."""
    aktuelles_jahr = (heute or date.today()).year
    if not pfad.exists():
        return []
    try:
        daten = json.loads(pfad.read_text(encoding="utf-8"))
        if daten.get("jahr") != aktuelles_jahr:
            return []
        geoeffnet = daten.get("geoeffnet", [])
        return sorted({int(t) for t in geoeffnet if 1 <= int(t) <= 24})
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return []


def speichere_fortschritt(
    geoeffnet: list[int], pfad: Path = FORTSCHRITT_DATEI, heute: date | None = None
) -> None:
    """Speichert geöffnete Türchen persistent in JSON."""
    aktuelles_jahr = (heute or date.today()).year
    daten = {"jahr": aktuelles_jahr, "geoeffnet": sorted(set(geoeffnet))}
    try:
        pfad.write_text(json.dumps(daten, indent=2), encoding="utf-8")
    except OSError as err:
        print(f"Hinweis: Fortschritt konnte nicht gespeichert werden: {err}")


def get_erlaubter_tag(testmodus: bool = False, heute: date | None = None) -> int:
    """Bestimmt, bis zu welchem Tag Türchen geöffnet werden dürfen."""
    if testmodus:
        return 24
    stichtag = heute or date.today()
    return min(24, stichtag.day) if stichtag.month == 12 else 0


def zeige_countdown(heute: date | None = None) -> str:
    """Gibt eine freundliche Countdown-Meldung bis Heiligabend zurück."""
    stichtag = heute or date.today()
    if stichtag.month == 12:
        if stichtag.day < 24:
            rest = 24 - stichtag.day
            tag_wort = "Tag" if rest == 1 else "Tage"
            return f"⏳ Heute ist der {stichtag.day}. Dezember – noch {rest} {tag_wort} bis Heiligabend!"
        if stichtag.day == 24:
            return "🎄 Heute ist Heiligabend! Das 24. Türchen wartet auf dich!"
        return "✨ Frohe Feiertage! Alle 24 Advents-Türchen sind freigeschaltet."
    return "📅 Hinweis: Außerhalb des Dezembers – aktiviere 'test', um alle Türchen auszuprobieren."


def zeige_countdown_winteranfang(heute: date | None = None, zeige_bild: bool = False) -> str:
    stichtag = heute or date.today()
    if stichtag.month == 12:
        if stichtag.day < 21:
            rest = 21 - stichtag.day
            tag_wort = "Tag" if rest == 1 else "Tage"
            return f"Heute ist der {stichtag.day}. Dezember – noch {rest} {tag_wort} bis zum Winterbeginn!"
        if stichtag.day == 21:
            if zeige_bild:
                zeige_winterbild()
            return "❄️ Der Winter ist im Anmarsch, bereite dich für eine wunderbare Winterzeit vor!"
        if zeige_bild:
            zeige_winterbild()
        return "❄️ Der Winter hat nun begonnen!"
    return ""


def zeig_countdown_silvester(heute: date | None = None) -> str:
    """Countdown bis Silvester."""
    stichtag = heute or date.today()
    if stichtag.month == 12 and stichtag.day < 31:
        rest = 31 -stichtag.day
        tag_wort = "Tag" if rest == 1 else "Tage"
        return  f"Heute ist der {stichtag.day}. Dezember- noch{rest}{tag_wort} bis zum Neujahr"


def zeig_countdown_stephanstag(heute: date | None = None) -> str:
    """Zeigt die Anzahl Tage bis Stephanstag (26. Dezember) an."""
    stichtag = heute or date.today()
    if stichtag.month == 12 and stichtag.day < 26:
        rest = 26 - stichtag.day
        tag_wort = "Tag" if rest == 1 else "Tage"
        return f"🎁 Heute ist der {stichtag.day}. Dezember – noch {rest} {tag_wort} bis zum Stephanstag!"
    return ""


def zeig_countdown_nikolaus(heute: date | None = None) -> str:
    """Zeigt den Status oder Countdown zum Nikolaustag (6. Dezember) an."""
    stichtag = heute or date.today()
    if stichtag.month == 12:
        if stichtag.day < 6:
            rest = 6 - stichtag.day
            tag_wort = "Tag" if rest == 1 else "Tage"
            return f"🎅 Noch {rest} {tag_wort} bis zum Nikolaustag (6. Dezember)!"
        if stichtag.day == 6:
            return "🎅 Heute ist Nikolaustag! Stiefel nicht vergessen!"
        return "🎅 Der Nikolaustag (6. Dezember) liegt in diesem Jahr schon hinter uns."
    return ""


def zeige_winterbild(pfad: Path = WINTERBILD) -> bool:
    """Öffnet das Winterbild, falls vorhanden."""
    if not pfad.exists():
        print(f"Hinweis: Kein Winterbild unter {pfad} gefunden.")
        return False
    try:
        with Image.open(pfad) as img:
            img.show()
        print(f"❄️ Winterbild wurde geöffnet: {pfad}")
        return True
    except (OSError, AttributeError) as err:
        print(f"Fehler beim Öffnen von {pfad}: {err}")
        return False


def zeig_countdown_neujahr(heute: date | None = None) -> str:
    """Zeigt den Status oder Countdown bis Neujahr (1. Januar) an."""
    stichtag = heute or date.today()
    if stichtag.month == 1 and stichtag.day == 1:
        return f"🎆 Frohes neues Jahr {stichtag.year}! Heute ist Neujahr (1. Januar)."

    naechstes_neujahr = date(stichtag.year + 1, 1, 1)
    rest = (naechstes_neujahr - stichtag).days
    tag_wort = "Tag" if rest == 1 else "Tage"
    return (
        f"🥂 Heute ist der {stichtag.day}.{stichtag.month}.{stichtag.year} – "
        f"noch {rest} {tag_wort} bis Neujahr (1. Januar {naechstes_neujahr.year})!"
    )


def zeig_countdown_weihnachten(heute: date | None = None) -> str:
    """Countdown bis Weihnachten."""
    stichtag = heute or date.today()

    weihnachten = date(stichtag.year, 12, 25)

    if stichtag > weihnachten:
        weihnachten = date(stichtag.year + 1, 12, 25)

    rest = (weihnachten - stichtag).days

    if rest == 0:
        return "🎄 Frohe Weihnachten! Heute ist der 1. Weihnachtstag!"

    return f"🎄 Noch {rest} Tage bis Weihnachten!"


def zeige_status_uebersicht(geoeffnet: list[int], erlaubter_tag: int) -> None:
    """Zeigt eine kompakte Fortschritts- und Dateiübersicht."""
    verfuegbare_offene = [t for t in range(1, erlaubter_tag + 1) if t not in geoeffnet]
    bilder_da = len(list(TUEREN_BILD_ORDNER.glob("tuerchen_*.png"))) if TUEREN_BILD_ORDNER.exists() else 0
    videos_da = len(list(TUEREN_VIDEO_ORDNER.glob("tuerchen_*.mp4"))) if TUEREN_VIDEO_ORDNER.exists() else 0

    print("\n📊 Kalender-Status:")
    print(f"  - Geöffnete Türchen: {len(geoeffnet)} / 24")
    print(f"  - Aktuell freigeschaltet bis Tag: {erlaubter_tag}")
    print(f"  - Noch nicht geöffnete freigeschaltete Türchen: {verfuegbare_offene or 'Keine'}")
    print(f"  - Generierte Türchen-Bilder: {bilder_da} | Videos: {videos_da}")


def zeige_kalender_gitter(
    geoeffnet: list[int],
    testmodus: bool = False,
    heute: date | None = None,
) -> None:
    """Zeichnet eine übersichtliche 4x6-Statusansicht aller 24 Türchen."""
    stichtag = heute or date.today()
    erlaubter_tag = get_erlaubter_tag(testmodus=testmodus, heute=stichtag)
    heute_tag = stichtag.day if stichtag.month == 12 else 0

    print("\n+------------------------------------------------------+")
    print("|              ADVENTSKALENDER 1 - 24 Türchen          |")
    print("+------------------------------------------------------+")

    for reihe in range(4):
        zeile_teile = []
        for spalte in range(6):
            tag = reihe * 6 + spalte + 1
            if tag in geoeffnet:
                symbol = f"[✔ {tag:02d}]"
            elif tag == heute_tag and tag <= erlaubter_tag:
                symbol = f"[★ {tag:02d}]"
            elif tag <= erlaubter_tag:
                symbol = f"[○ {tag:02d}]"
            else:
                symbol = f"[🔒{tag:02d}]"
            zeile_teile.append(symbol)
        print("| " + " ".join(zeile_teile) + " |")

    print("+------------------------------------------------------+")
    print(f"  ✔ Geöffnet ({len(geoeffnet)}/24)  |  ★ Heute  |  ○ Offen  |  🔒 Gesperrt")


def oeffne_tuerchen(
    tag: int,
    tueren: dict[str, dict[str, str]],
    geoeffnet: list[int],
    testmodus: bool = False,
    heute: date | None = None,
    fortschritt_pfad: Path = FORTSCHRITT_DATEI,
    interaktiv: bool = True,
) -> bool:
    """Öffnet ein Türchen, zeigt Inhalt/ASCII/Rätsel und aktualisiert den Fortschritt."""
    if not 1 <= tag <= 24:
        print("Bitte eine Zahl zwischen 1 und 24 eingeben.")
        return False

    erlaubter_tag = get_erlaubter_tag(testmodus=testmodus, heute=heute)
    if tag > erlaubter_tag:
        print(f"🔒 Türchen {tag} ist noch verschlossen. Geduld!")
        return False

    neu_geoeffnet = tag not in geoeffnet
    if neu_geoeffnet:
        geoeffnet.append(tag)
        geoeffnet.sort()
        speichere_fortschritt(geoeffnet, pfad=fortschritt_pfad, heute=heute)

    if tag == erlaubter_tag and not testmodus:
        print(f"🎉 Das Türchen für heute am Tag {erlaubter_tag} ist offen!")

    if interaktiv:
        _animierte_tueroeffnung(tag)

    eintrag = tueren.get(str(tag), {"titel": f"Türchen {tag}", "text": "Kein Inhalt hinterlegt."})
    titel = eintrag.get("titel", f"Türchen {tag}")
    text = eintrag.get("text", "")

    print(f"\n=== Türchen {tag}: {titel} ===")
    print(text)

    if "frage" in eintrag and interaktiv:
        _stelle_raetsel(eintrag)
    elif interaktiv:
        _stelle_zufallsquiz(tag)

    if interaktiv:
        _ueberraschung(tag)

    motiv = ASCII_MOTIVE.get(tag)
    if motiv:
        print()
        print(motiv)

    if interaktiv:
        erstelle_tuerchen_bild(
            tag=tag,
            titel=titel,
            geoeffnet_anzahl=len(geoeffnet),
        )
        spiele_glockensound(tag=tag)
        print(f"\n🎬 Erstelle MP4 für Türchen {tag}...")
        erstelle_tuerchen_mp4(
            tag=tag,
            titel=titel,
            geoeffnet_anzahl=len(geoeffnet),
        )

    if tag == 24 and interaktiv:
        print("\n🎬 Erstelle dein animiertes Weihnachts-Abschlussvideo...")
        erstelle_abschluss_mp4(geoeffnet_anzahl=len(geoeffnet))

    return True


def _animierte_tueroeffnung(tag: int) -> None:
    """Kleine Konsolenanimation, bevor der Inhalt eines Türchens erscheint."""
    rahmen = ["       ✨", "      🎁🎁", "     🎄🎁🎄", "    ✨🎄🎁🎄✨"]
    print(f"\n🚪 Türchen {tag:02d} wird geöffnet...")
    for zeile in rahmen:
        print("\r" + zeile.center(34), end="", flush=True)
        time.sleep(0.16)
    print("\n🎉 Tadaa!\n")


QUIZ_FRAGEN = [
    {"frage": "Wie viele Rentiere ziehen traditionell den Schlitten des Weihnachtsmanns (ohne Rudolph)?",
     "optionen": ["6", "8", "9", "10"], "antwort": "8",
     "erklaerung": "In der bekannten Tradition sind es acht Rentiere vor Rudolph."},
    {"frage": "Welche Pflanze wird zur Weihnachtszeit oft als Dekoration verwendet?",
     "optionen": ["Mistel", "Sonnenblume", "Lavendel", "Kaktus"], "antwort": "Mistel",
     "erklaerung": "Mistelzweige sind ein klassischer Weihnachtsschmuck."},
    {"frage": "In welchem Monat feiern wir Weihnachten?",
     "optionen": ["Oktober", "November", "Dezember", "Januar"], "antwort": "Dezember",
     "erklaerung": "Weihnachten wird am 24./25. Dezember gefeiert."},
]

GESCHENKE = [
    "🎁 Du hast einen gemütlichen Weihnachtsfilm-Abend gewonnen!",
    "🍪 Ein unsichtbarer Elf spendiert dir eine Portion Weihnachtsguetzli!",
    "⭐ Glücksbringer freigeschaltet: Ein Stern leuchtet heute für dich.",
    "☕ Gutschein für eine Tasse heisse Schokolade – zumindest in Gedanken!",
    "🧦 Ein Paar kuschelige Weihnachtssocken wartet auf dich!",
    "🎶 Deine Überraschung: Ein spontanes Weihnachtslied mitsummen!",
]


def _stelle_raetsel(eintrag: dict[str, str]) -> None:
    """Stellt ein Rätsel aus tueren.json; akzeptiert optionale Antwortmöglichkeiten."""
    print(f"\n❓ Rätsel: {eintrag['frage']}")
    optionen = [x.strip() for x in eintrag.get("optionen", "").split("|") if x.strip()]
    if optionen:
        for nummer, option in enumerate(optionen, 1):
            print(f"  {nummer}. {option}")
        eingabe = input("Deine Wahl (Nummer oder Antwort): ").strip()
        if eingabe.isdigit() and 1 <= int(eingabe) <= len(optionen):
            eingabe = optionen[int(eingabe) - 1]
        if eingabe.casefold() == eintrag.get("antwort", "").casefold():
            print("✅ Richtig! Super gemacht!")
        else:
            print("💡 Noch nicht ganz – die Lösung lautet:", eintrag.get("antwort", "Überraschung!"))
    else:
        input("Deine Antwort (Enter zum Auflösen): ")
        print(f"💡 Lösung: {eintrag.get('antwort', 'Überraschung!')}")


def _stelle_zufallsquiz(tag: int) -> None:
    """Stellt bei Türchen ohne eigenes Rätsel eine kleine Quizfrage."""
    frage = QUIZ_FRAGEN[(tag - 1) % len(QUIZ_FRAGEN)]
    print(f"\n🧠 Mini-Quiz: {frage['frage']}")
    for nummer, option in enumerate(frage["optionen"], 1):
        print(f"  {nummer}. {option}")
    wahl = input("Deine Antwort (Nummer): ").strip()
    if wahl.isdigit() and 1 <= int(wahl) <= len(frage["optionen"]):
        antwort = frage["optionen"][int(wahl) - 1]
        if antwort.casefold() == frage["antwort"].casefold():
            print("🏆 Richtig! Du bist ein Weihnachtsprofi!")
        else:
            print(f"💡 Die richtige Antwort ist: {frage['antwort']}")
    else:
        print(f"💡 Lösung: {frage['antwort']}")
    print(frage["erklaerung"])


def _ueberraschung(tag: int) -> None:
    """Zeigt ein zufälliges kleines Geschenk nach dem Öffnen."""
    rng = random.Random(1200 + tag)
    print("\n🎊 Deine kleine Überraschung:")
    print(rng.choice(GESCHENKE))


def zeige_live_countdown() -> None:
    """Zeigt einen sekündlich aktualisierten Countdown bis Heiligabend."""
    jetzt = datetime.now()
    ziel_jahr = jetzt.year if (jetzt.month, jetzt.day) < (12, 24) else jetzt.year + 1
    ziel = datetime(ziel_jahr, 12, 24)
    print("\n⏳ Live-Countdown bis Heiligabend – mit Strg+C zurück zum Kalender.")
    try:
        while True:
            rest = ziel - datetime.now()
            sekunden = max(0, int(rest.total_seconds()))
            tage, rest_s = divmod(sekunden, 86400)
            stunden, rest_s = divmod(rest_s, 3600)
            minuten, sek = divmod(rest_s, 60)
            print(f"🎄 Noch {tage:03d} Tage  {stunden:02d}:{minuten:02d}:{sek:02d} bis zum 24. Dezember {ziel_jahr}.", end="\r", flush=True)
            if sekunden <= 0:
                print("\n🎅 Frohe Weihnachten!")
                break
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nCountdown beendet – zurück zum Kalender.")


def oeffne_bonus_tuerchen(geoeffnet: list[int]) -> bool:
    """Geheimes Bonus-Türchen nach dem Öffnen aller 24 regulären Türchen."""
    if len(set(geoeffnet)) < 24:
        fehlen = 24 - len(set(geoeffnet))
        print(f"🔐 Das Bonus-Türchen ist noch geheim. Öffne zuerst alle 24 Türchen (noch {fehlen}).")
        return False
    print("\n🌟🌟 GEHEIMES BONUS-TÜRCHEN 🌟🌟")
    print("Du hast den ganzen Adventskalender geschafft!")
    print(random.choice([
        "🎁 Bonus: Ein extra grosses Weihnachtskompliment – du hast Ausdauer bewiesen!",
        "✨ Bonus: Der Weihnachtsstern erfüllt dir einen kleinen Herzenswunsch.",
        "🏅 Bonus-Auszeichnung: Meister/in der Adventsüberraschungen!",
    ]))
    return True


def play_kalendar(
    pfad: Path = DATEI,
    fortschritt_pfad: Path = FORTSCHRITT_DATEI,
) -> None:
    zeige_weihnachtskalender_bild()
    print(ASCII_SDCII)
    tueren = lade_tueren(pfad)
    geoeffnet = lade_fortschritt(pfad=fortschritt_pfad)
    testmodus = False

    print(zeige_countdown())
    for msg in (
        zeig_countdown_nikolaus(),
        zeig_countdown_stephanstag(),
        zeig_countdown_neujahr(),
        zeig_countdown_weihnachten(),
        zeige_countdown_winteranfang(zeige_bild=True),
    ):
        if msg:
            print(msg)

    while True:
        zeige_kalender_gitter(geoeffnet, testmodus=testmodus)
        modus_hinweis = " [TESTMODUS AN]" if testmodus else ""
        auswahl = (
            input(
                f"\nTürchen (1–24), 'zufall', 'status', 'test', 'video', 'bild', "
                f"'alle24', 'kalenderbild', 'winterbild', 'countdown', 'bonus', 'reset' oder 'q'{modus_hinweis}: "
            )
            .strip()
            .lower()
        )

        if auswahl == "q":
            print("Bis morgen beim nächsten Türchen! Frohe Adventszeit!")
            break
        if auswahl == "winterbild":
            zeige_winterbild()
            continue

        if auswahl == "countdown":
            zeige_live_countdown()
            continue

        if auswahl == "bonus":
            oeffne_bonus_tuerchen(geoeffnet)
            continue

        if auswahl == "test":
            testmodus = not testmodus
            status = "aktiviert" if testmodus else "deaktiviert"
            print(f"Testmodus {status}.")
            continue

        if auswahl == "status":
            zeige_status_uebersicht(geoeffnet, get_erlaubter_tag(testmodus=testmodus))
            continue

        if auswahl == "zufall":
            erlaubter = get_erlaubter_tag(testmodus=testmodus)
            if erlaubter <= 0:
                print("Aktuell ist kein Türchen freigeschaltet (aktiviere 'test').")
                continue
            kandidaten = [t for t in range(1, erlaubter + 1) if t not in geoeffnet]
            pool = kandidaten if kandidaten else list(range(1, erlaubter + 1))
            gewaehlt = random.choice(pool)
            oeffne_tuerchen(
                gewaehlt,
                tueren,
                geoeffnet,
                testmodus=testmodus,
                fortschritt_pfad=fortschritt_pfad,
            )
            continue

        if auswahl == "reset":
            geoeffnet.clear()
            speichere_fortschritt(geoeffnet, pfad=fortschritt_pfad)
            print("🔄 Fortschritt für das aktuelle Jahr wurde zurückgesetzt.")
            continue

        if auswahl == "video":
            print("🎬 Rendere animiertes Schneefall-Abschlussvideo...")
            erstelle_abschluss_mp4(geoeffnet_anzahl=len(geoeffnet))
            continue

        if auswahl == "bild":
            abschlussbild(geoeffnet_anzahl=len(geoeffnet))
            continue

        if auswahl == "kalenderbild":
            zeige_weihnachtskalender_bild()
            continue

        if auswahl == "alle24":
            erstelle_alle_24_bilder(tueren_pfad=pfad)
            continue

        try:
            tag = int(auswahl)
        except ValueError:
            print("Ungültige Eingabe.")
            continue

        oeffne_tuerchen(
            tag,
            tueren,
            geoeffnet,
            testmodus=testmodus,
            fortschritt_pfad=fortschritt_pfad,
        )


if __name__ == "__main__":
    play_kalendar()
