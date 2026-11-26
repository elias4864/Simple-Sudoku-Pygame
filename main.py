
import tkinter as tk

# Add Grid
feld = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9]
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
    [3, 4, 5, 2, 8, 6, 1, 7, 9]
]

fenster = tk.Tk()
fenster.title("Dein persönliches Sudoku")

eingaben = []

for i in range(9):
    zeile = []

    for j in range(9):
        e = tk.Entry(fenster, width=3, justify="center")
        e.grid(row=i, column=j, padx=2, pady=2)

        if feld[i][j] != 0:
            e.insert(0, str(feld[i][j]))
            e.config(state="readonly")

        zeile.append(e)

    eingaben.append(zeile)


def pruefen():
    for i in range(9):
        for j in range(9):

            wert = eingaben[i][j].get()

            if wert == "":
                ergebnis.config(
                    text="Noch nicht fertig!",
                    fg="orange"
                )
                return

            if not wert.isdigit() or int(wert) != loesung[i][j]:
                ergebnis.config(
                    text="Leider falsch! Versuch es nochmal.",
                    fg="red"
                )
                return

    ergebnis.config(
        text="Glückwunsch! Sudoku richtig gelöst!",
        fg="green"
    )


button = tk.Button(
    fenster,
    text="Prüfen",
    command=pruefen
)
button.grid(row=9, column=0, columnspan=9)

ergebnis = tk.Label(fenster, text="")
ergebnis.grid(row=10, column=0, columnspan=9)

fenster.mainloop()
