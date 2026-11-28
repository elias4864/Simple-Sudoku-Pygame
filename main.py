
import time
import tkinter as tk

# Richtige Lösung
loesung = [
    [5, 3, 4, 6, 7, 8, 9, 1, 2],
    [6, 7, 2, 1, 9, 5, 3, 4, 8],
    [1, 9, 8, 3, 4, 2, 5, 6, 7],
    [8, 5, 9, 7, 6, 1, 4, 2, 3],
    [4, 2, 6, 8, 5, 3, 7, 9, 1],
    [7, 1, 3, 9, 2, 4, 8, 5, 6],
    [9, 6, 1, 5, 3, 7, 2, 8, 4],
    [2, 8, 7, 4, 1, 9, 6, 3, 5],
    [3, 4, 5, 2, 8, 6, 1, 7, 9],
]

# Drei Schwierigkeitsstufen
level = {
    "Leicht": [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ],

    "Mittel": [
        [5, 0, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 0, 5, 0, 0, 0],
        [0, 9, 0, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [0, 2, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 0],
        [0, 6, 0, 0, 0, 0, 2, 0, 0],
        [0, 0, 0, 4, 0, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9],
    ],

    "Schwer": [
        [0, 0, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 0, 0, 5, 0, 0, 0],
        [0, 9, 0, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 0, 0, 0, 0, 3],
        [0, 2, 0, 0, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 0],
        [0, 6, 0, 0, 0, 0, 2, 0, 0],
        [0, 0, 0, 4, 0, 0, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 0],
    ],
}

feld = [zeile[:] for zeile in level["Leicht"]]

# Fenster
fenster = tk.Tk()
fenster.title("My First Sudoku")
fenster.config(bg="#8A2BE2")

eingaben = []
timer_id = None

# Sudoku-Felder erstellen
for i in range(9):
    zeile = []

    for j in range(9):
        e = tk.Entry(
            fenster,
            width=3,
            justify="center",
            font=("Arial", 16)
        )

        e.grid(row=i, column=j, padx=2, pady=2)

        zeile.append(e)

    eingaben.append(zeile)


# Ergebnis-Label
ergebnis = tk.Label(
    fenster,
    text="",
    bg="#8A2BE2",
    fg="white"
)
ergebnis.grid(row=11, column=0, columnspan=9)


# Sudoku anzeigen
def sudoku_anzeigen():
    for i in range(9):
        for j in range(9):
            e = eingaben[i][j]

            e.config(state="normal")
            e.delete(0, tk.END)
            e.config(bg="white")

            if feld[i][j] != 0:
                e.insert(0, str(feld[i][j]))
                e.config(state="readonly")


# Schwierigkeitsstufe wechseln
def level_wechseln(*args):
    global feld

    feld = [
        zeile[:]
        for zeile in level[schwierigkeit.get()]
    ]

    sudoku_anzeigen()
    ergebnis.config(text="")


# Sudoku überprüfen
def pruefen():
    alles_richtig = True

    for i in range(9):
        for j in range(9):

            if feld[i][j] != 0:
                continue

            wert = eingaben[i][j].get().strip()

            if wert == "":
                eingaben[i][j].config(bg="white")
                alles_richtig = False

            elif wert == str(loesung[i][j]):
                eingaben[i][j].config(bg="lightgreen")

            else:
                eingaben[i][j].config(bg="red")
                alles_richtig = False

    if alles_richtig:
        ergebnis.config(
            text="Sudoku erfolgreich gelöst!",
            fg="lightgreen"
        )

    else:
        ergebnis.config(
            text="Einige Zahlen sind noch falsch!",
            fg="yellow"
        )


# Schwierigkeitsmenü
schwierigkeit = tk.StringVar(value="Leicht")

menue = tk.OptionMenu(
    fenster,
    schwierigkeit,
    "Leicht",
    "Mittel",
    "Schwer"
)

menue.grid(row=9, column=0, columnspan=9, pady=6)

schwierigkeit.trace_add("write", level_wechseln)


# Prüfen-Button
button = tk.Button(
    fenster,
    text="Prüfen",
    bg="blue",
    fg="white",
    command=pruefen
)

button.grid(row=10, column=0, columnspan=9, pady=4)


# Zeitmessung
zeit_label = tk.Label(
    fenster,
    text="Zeit: 0 Sekunden",
    bg="#8A2BE2",
    fg="white"
)

zeit_label.grid(row=12, column=0, columnspan=9, pady=6)


def zeit_messen(startzeit=None):
    global timer_id

    if not fenster.winfo_exists():
        return

    if startzeit is None:
        startzeit = time.time()

    vergangen = int(time.time() - startzeit)

    zeit_label.config(
        text=f"Zeit: {vergangen} Sekunden"
    )

    timer_id = fenster.after(
        1000,
        zeit_messen,
        startzeit
    )


# Spiel starten
sudoku_anzeigen()
zeit_messen()

fenster.mainloop()
