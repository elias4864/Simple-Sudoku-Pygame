from datetime import date
import json
from pathlib import Path
from PIL import Image, ImageDraw,ImageFont
import numpy as np
from moviepy import ColorClip, CompositeVideoClip, TextClip,ImageClip

from art_pictures_and_more.art import ASCII_MOTIVE, ASCII_SDCII

BASE_DIR = Path(__file__).resolve().parent
DATEI = BASE_DIR.parent.parent / "tueren.json"

STANDARD_TUEREN = {
    str(tag): f"Überraschung an Tag {tag}: Frohe Weihnachtszeit!"
    for tag in range(1, 25)
}

def erstelle_abschluss_mp4(pfad: str = "abschluss.mp4") -> None:
    bild = Image.new("RGB", (1280, 720), color=(20, 40, 70))
    zeichner = ImageDraw.Draw(bild)

    try:
        schrift = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", size=64)
    except OSError:
        schrift = ImageFont.load_default()

    zeichner.text((380, 320), "Frohe Weihnachten!", fill=(255, 255, 255), font=schrift)

    clip = ImageClip(np.array(bild)).with_duration(4)
    clip.write_videofile(pfad, fps=24)

def  abschlussbild(pfad: Path =  Path("Weihnachten.jpg")) ->None:
    bild = Image.new("RGB", (800, 400), color=(25, 45, 75))
    zeichner = ImageDraw.Draw(bild)
    zeichner.text((120, 180), "Frohe Weihnachten! Danke fürs Mitmachen.", fill=(255, 255, 255))
    bild.save(pfad)
    bild.show()



def lade_tueren(pfad: Path = DATEI) -> dict[str, str]:
    if not pfad.exists():
        pfad.write_text(
            json.dumps(STANDARD_TUEREN, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return STANDARD_TUEREN.copy()

    try:
        daten = json.loads(pfad.read_text(encoding="utf-8"))
        if isinstance(daten, dict):
            return {str(k): str(v) for k, v in daten.items()}
    except json.JSONDecodeError:
        print("Warnung: 'tueren.json' ist ungültig. Nutze Standard-Türchen.")

    return STANDARD_TUEREN.copy()


def oeffne_tuerchen(
    tag: int, tueren: dict[str, str], testmodus: bool = False
) -> None:
    if not 1 <= tag <= 24:
        print("Bitte eine Zahl zwischen 1 und 24 eingeben.")
        return

    heute = date.today()
    erlaubter_tag = 24 if testmodus else (heute.day if heute.month == 12 else 0)

    if tag > erlaubter_tag:
        print(f"Türchen {tag} ist noch verschlossen. Geduld!")
        return

    if tag == erlaubter_tag:
        print("Das Türchen ist für heute offen!")

    print(f"\n--- Türchen {tag} ---")
    print(tueren.get(str(tag), "Kein Inhalt hinterlegt."))

    motiv = ASCII_MOTIVE.get(tag)
    if motiv:
        print()
        print(motiv)


def play_kalendar(pfad: Path = DATEI) -> None:
    print(ASCII_SDCII)
    tueren = lade_tueren(pfad)
    testmodus = False

    while True:
        modus_hinweis = " [TESTMODUS AN]" if testmodus else ""
        auswahl = (
            input(
                f"\nWelches Türchen (1–24) öffnen? ('test' umschalten, 'q' beenden){modus_hinweis}: "
            )
            .strip()
            .lower()
        )

        if auswahl == "q":
            erstelle_abschluss_mp4()
            break

        if auswahl == "test":
            testmodus = not testmodus
            status = "aktiviert" if testmodus else "deaktiviert"
            print(f"Testmodus {status}.")
            continue

        try:
            tag = int(auswahl)
        except ValueError:
            print("Ungültige Eingabe.")
            continue

        oeffne_tuerchen(tag, tueren, testmodus=testmodus)


