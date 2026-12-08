import datetime
import json
from pathlib import Path
from art_pictures_and_more.art import ASCII_MOTIVE
from art_pictures_and_more.art import ASCII_SDCII
print (ASCII_SDCII)
def play_kalendar():
    DATEI = Path("../../tueren.json")





    STANDARD_TUEREN = {
        str(tag): f"Überraschung an Tag {tag}: Frohe Weihnachtszeit!"
        for tag in range(1, 25)
    }


    def lade_tueren() -> dict[str, str]:
        if not DATEI.exists():
            DATEI.write_text(
                json.dumps(STANDARD_TUEREN, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            return STANDARD_TUEREN.copy()

        try:
            daten = json.loads(DATEI.read_text(encoding="utf-8"))
            if isinstance(daten, dict):
                return {str(k): str(v) for k, v in daten.items()}
        except json.JSONDecodeError:
            print("Warnung: 'tueren.json' ist ungültig. Nutze Standard-Türchen.")

        return STANDARD_TUEREN.copy()


    def oeffne_tuerchen(tag: int, tueren: dict[str, str], testmodus: bool = False) -> None:
        if not 1 <= tag <= 24:
            print("Bitte eine Zahl zwischen 1 und 24 eingeben.")
            return

        heute = datetime.date.today()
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


    def main() -> None:
        tueren = lade_tueren()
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


    if __name__ == "__main__":
        main()
play_kalendar()