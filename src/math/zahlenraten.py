import random
from pathlib import Path

RUNDEN = 5
MATH_DIR = Path(__file__).resolve().parent
SRC_DIR = MATH_DIR.parent


def zahlenraten(punkte: int = 0) -> int:
    print("Willkommen beim offiziellen Mathe-Rätsel!\n")

    for i in range(RUNDEN):
        zahl1 = random.randint(1, 15)
        zahl2 = random.randint(1, 15)
        operator = random.choice(["+", "-", "*"])

        if operator == "+":
            loesung = zahl1 + zahl2
        elif operator == "-":
            loesung = zahl1 - zahl2
        else:
            loesung = zahl1 * zahl2

        while True:
            eingabe = input(
                f"Aufgabe {i + 1}: Was ist {zahl1} {operator} {zahl2}? "
            ).strip()
            try:
                antwort = int(eingabe)
                break
            except ValueError:
                print("Bitte eine gültige Ganzzahl eingeben.")

        if antwort == loesung:
            print("Richtig!\n")
            punkte += 1
        else:
            print(f"Falsch! Die richtige Antwort wäre {loesung} gewesen.\n")

    print(f"Fertig! Du hast {punkte} von {RUNDEN} Punkten erreicht.")
    return punkte


if __name__ == "__main__":
    zahlenraten()