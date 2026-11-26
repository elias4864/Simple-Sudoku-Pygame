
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
fenster.title("My first Sudoku")
fenster.config(bg="#8A2BE2")

eingaben = []

# Sudoku erstellen
for i in range(9):
    zeile = []

    for j in range(9):
        e = tk.Entry(
            fenster,
            width=3,
            justify="center"
        )
        e.grid(row=i, column=j, padx=2, pady=2)

        if feld[i][j] != 0:
            e.insert(0, str(feld[i][j]))
            e.config(state="readonly")

        zeile.append(e)

    eingaben.append(zeile)


# Sudoku überprüfen
def pruefen():
    alles_richtig = True

    for i in range(9):
        for j in range(9):

            # Vorgegebene Zahlen überspringen
            if feld[i][j] != 0:
                continue

            wert = eingaben[i][j].get()

            if wert == "":
                eingaben[i][j].config(bg="white")
                alles_richtig = False

            elif wert == str(loesung[i][j]):
                eingaben[i][j].config(bg="lightgreen")
            elif wert == str(loesung[i][j]):
                eingaben[i][j].config(bg="yellow")

            else:
                eingaben[i][j].config(bg="red")
                alles_richtig = False

    if alles_richtig:
        ergebnis.config(
            text="Sudoku erfolgreich gelöst!",
            fg="green"
        )
        fenster.after(1500, fenster.destroy)

    else:
        ergebnis.config(
            text="Einige Zahlen sind noch falsch!",
            fg="red"
        )

schwierigkeit = tk.StringVar(value="Leicht")


menue = tk.OptionMenu(fenster,schwierigkeit,"Leicht","Mittel", "Schwer", schwierigkeit)
menue.grid(row=1, column=0, columnspan=9)
# Prüfen-Button
button = tk.Button(
    fenster,
    text="Prüfen",
    bg="blue",
    fg="white",
    command=pruefen
)
button.grid(row=9, column=0, columnspan=9)

# Ergebnis
ergebnis = tk.Label(
    fenster,
    text="",
    bg="#8A2BE2",
    fg="black"
)
ergebnis.grid(row=10, column=0, columnspan=9)

fenster.mainloop()
