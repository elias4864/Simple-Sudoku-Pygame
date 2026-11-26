import time
import tkinter as tk

# Sudoku-Feld
feld = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]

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

fenster = tk.Tk()
fenster.title("My first Sudoku")
fenster.config(bg="#8A2BE2")

eingaben = []
timer_id = None

# Sudoku erstellen (Zeilen 0-8)
for i in range(9):
    zeile = []
    for j in range(9):
        e = tk.Entry(
            fenster,
            width=3,
            justify="center",
        )
        e.grid(row=i, column=j, padx=2, pady=2)

        if feld[i][j] != 0:
            e.insert(0, str(feld[i][j]))
            e.config(state="readonly")

        zeile.append(e)
    eingaben.append(zeile)


# Sudoku überprüfen
def pruefen():
    global timer_id
    alles_richtig = True

    for i in range(9):
        for j in range(9):
            # Vorgegebene Zahlen überspringen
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
        if timer_id is not None:
            fenster.after_cancel(timer_id)
        ergebnis.config(
            text="Sudoku erfolgreich gelöst!",
            fg="lightgreen",
        )
        fenster.after(1500, fenster.destroy)
    else:
        ergebnis.config(
            text="Einige Zahlen sind noch falsch!",
            fg="yellow",
        )


# Schwierigkeitsmenü (Zeile 9)
schwierigkeit = tk.StringVar(value="Leicht")
menue = tk.OptionMenu(fenster, schwierigkeit, "Leicht", "Mittel", "Schwer")
menue.grid(row=9, column=0, columnspan=9, pady=(6, 2))

# Prüfen-Button (Zeile 10)
button = tk.Button(
    fenster,
    text="Prüfen",
    bg="blue",
    fg="white",
    command=pruefen,
)
button.grid(row=10, column=0, columnspan=9, pady=4)

# Ergebnis (Zeile 11)
ergebnis = tk.Label(
    fenster,
    text="",
    bg="#8A2BE2",
    fg="white",
)
ergebnis.grid(row=11, column=0, columnspan=9)

# Zeitmessung (Zeile 12)
zeit_label = tk.Label(
    fenster,
    text="Zeit: 0 Sekunden",
    bg="#8A2BE2",
    fg="white",
)
zeit_label.grid(row=12, column=0, columnspan=9, pady=(0, 6))


def zeit_messen(startzeit=None):
    global timer_id
    if not fenster.winfo_exists():
        return

    if startzeit is None:
        startzeit = time.time()

    vergangen = int(time.time() - startzeit)
    zeit_label.config(text=f"Zeit: {vergangen} Sekunden")
    timer_id = fenster.after(1000, zeit_messen, startzeit)


zeit_messen()
fenster.mainloop()