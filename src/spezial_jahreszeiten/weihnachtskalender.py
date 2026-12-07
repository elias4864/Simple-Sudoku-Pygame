import datetime
import json
from pathlib import Path

DATEI = Path("../../tueren.json")

ASCII_SDCII = "\n".join([
    "  ____  ____   ____ ___ ___ ",
    " / ___||  _ \\ / ___|_ _|_ _|",
    " \\___ \\| | | | |    | | | | ",
    "  ___) | |_| | |___ | | | | ",
    " |____/|____/ \\____|___|___|",
])

ASCII_MOTIVE: dict[int, str] = {
    1: "\n".join([
        ASCII_SDCII,
        "",
        "   *",
        "  /.\\",
        " /..*\\",
        "/_____\\",
        "  | |",
    ]),
    2: "\n".join([
        '  _.-""""-._',
        ".'  _  _  '.",
        "|  (o)(o)  |",
        "|   .::.   |",
        " '._'--'_.'",
    ]),
    3: "\n".join([
        "   .::.",
        " .:':':':.",
        " :  * *  :",
        "  ':   :'",
        "    ':.'",
    ]),
    4: "\n".join([
        "  /\\    /\\",
        " /  \\__/  \\",
        "|  o    o  |",
        "|    /\\    |",
        " \\  \\__/  /",
        "  \\/    \\/",
    ]),
    5: "\n".join([
        '    _.-""""-.',
        "  .'  .-.   '.",
        " /   /   \\    \\",
        "|   |  *  |    |",
        " \\   \\___/    /",
        "  '.________.'",
    ]),
    6: "\n".join([
        "     /\\",
        "    /  \\",
        "   / <> \\",
        "  /  /\\  \\",
        " /__/  \\__\\",
        "    |  |",
    ]),
    7: "\n".join([
        "   .--.",
        "  /.-. '----------.",
        "  \\'-' .--\"--\"\"-\"-'",
        "   '--'",
    ]),
    8: "\n".join([
        "    .-.",
        "   (   )",
        "  .-' '-.",
        " (  * *  )",
        "  '-. .-'",
        "     '",
    ]),
    9: "\n".join([
        "  /\\_/\\",
        " ( o.o )",
        "  > ^ <",
        " /     \\",
        "(__) (__)",
    ]),
    10: "\n".join([
        '   .-""""-.',
        "  /  .  .  \\",
        " |  (o)(o)  |",
        " |    __    |",
        "  \\  '--'  /",
        "   '------'",
    ]),
    11: "\n".join([
        "    *  .  *",
        "  .  \\ | /  .",
        "    --(*)--",
        "  .  / | \\  .",
        "    *  '  *",
    ]),
    12: "\n".join([
        '   .-""""-.',
        "  /        \\",
        " |  O    O  |",
        " |   \\__/   |",
        "  \\        /",
        "   '------'",
    ]),
    13: "\n".join([
        "    _.._",
        "   /    \\",
        "  |  ()  |",
        "  |  /\\  |",
        "   \\____/",
        "    |  |",
    ]),
    14: "\n".join([
        '   .-""""-.',
        "  /  *  *  \\",
        " |    __    |",
        " |   /  \\   |",
        "  \\  \\__/  /",
        "   '------'",
    ]),
    15: "\n".join([
        "    /\\",
        "   /  \\  /\\",
        "  /    \\/  \\",
        " /  /\\  /\\  \\",
        "/__/  \\/  \\__\\",
        "   |  ||  |",
    ]),
    16: "\n".join([
        "   .---.",
        "  / o o \\",
        " |   ^   |",
        " |  \\_/  |",
        "  \\     /",
        "   '---'",
    ]),
    17: "\n".join([
        "    .  *  .",
        "   *  /_\\  *",
        "  .  /___\\  .",
        "    /_____\\",
        "      | |",
    ]),
    18: "\n".join([
        '   .-""""-.',
        "  /  .  .  \\",
        " |  <    >  |",
        " |   \\__/   |",
        "  \\        /",
        "   '------'",
    ]),
    19: "\n".join([
        "     /\\",
        "    /  \\",
        "   / *  \\",
        "  /    * \\",
        " /________\\",
        "    |  |",
    ]),
    20: "\n".join([
        '   .-""""-.',
        "  /  o  o  \\",
        " |    __    |",
        "  \\  (  )  /",
        "   \\  ''  /",
        "    '----'",
    ]),
    21: "\n".join([
        "    *    *",
        "  .  \\  /  .",
        " --- (  ) ---",
        "  .  /  \\  .",
        "    *    *",
    ]),
    22: "\n".join([
        '   .-""""-.',
        "  /  ^  ^  \\",
        " |    __    |",
        " |   (  )   |",
        "  \\        /",
        "   '------'",
    ]),
    23: "\n".join([
        "     /\\",
        "    /  \\",
        "   / *  \\",
        "  /  *   \\",
        " /________\\",
        "    |  |",
    ]),
    24: "\n".join([
        "      *",
        "     / \\",
        "    / * \\",
        "   / * * \\",
        "  / * * * \\",
        " /_________\\",
        "    |   |",
        "  Frohes Fest!",
    ]),
}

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