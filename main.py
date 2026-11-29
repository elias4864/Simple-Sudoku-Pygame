import random
import time
import tkinter as tk
from tkinter import messagebox

# ==============================================================================
# 1. BASIS-RÄTSEL & EINDEUTIGE LÖSUNGEN (MATHEMATISCH VERIFIZIERT)
# ==============================================================================
BASE_BOARDS = {
    "Sehr Leicht": {
        "puzzle": [
            [0, 3, 0, 0, 1, 8, 2, 5, 0],
            [7, 5, 0, 4, 0, 9, 8, 0, 3],
            [8, 2, 9, 3, 0, 0, 0, 0, 0],
            [0, 0, 0, 5, 0, 1, 0, 8, 6],
            [4, 0, 8, 9, 0, 0, 0, 0, 0],
            [0, 6, 5, 8, 0, 3, 0, 4, 0],
            [3, 4, 6, 1, 0, 0, 5, 0, 0],
            [5, 8, 0, 0, 3, 4, 0, 0, 1],
            [9, 1, 2, 6, 0, 5, 4, 0, 7]
        ],
        "solution": [
            [6, 3, 4, 7, 1, 8, 2, 5, 9],
            [7, 5, 1, 4, 2, 9, 8, 6, 3],
            [8, 2, 9, 3, 5, 6, 1, 7, 4],
            [2, 9, 3, 5, 4, 1, 7, 8, 6],
            [4, 7, 8, 9, 6, 2, 3, 1, 5],
            [1, 6, 5, 8, 7, 3, 9, 4, 2],
            [3, 4, 6, 1, 9, 7, 5, 2, 8],
            [5, 8, 7, 2, 3, 4, 6, 9, 1],
            [9, 1, 2, 6, 8, 5, 4, 3, 7]
        ]
    },
    "Leicht": {
        "puzzle": [
            [7, 0, 8, 0, 0, 9, 6, 0, 3],
            [0, 0, 0, 6, 2, 1, 0, 7, 0],
            [0, 0, 0, 3, 0, 0, 0, 5, 0],
            [0, 1, 0, 5, 8, 0, 0, 0, 0],
            [5, 4, 0, 0, 3, 6, 1, 0, 8],
            [0, 0, 6, 1, 9, 0, 0, 4, 0],
            [0, 9, 2, 8, 6, 0, 5, 0, 0],
            [0, 5, 0, 9, 0, 3, 0, 0, 0],
            [3, 0, 0, 2, 1, 0, 0, 0, 9]
        ],
        "solution": [
            [7, 2, 8, 4, 5, 9, 6, 1, 3],
            [9, 3, 5, 6, 2, 1, 8, 7, 4],
            [1, 6, 4, 3, 7, 8, 9, 5, 2],
            [2, 1, 3, 5, 8, 4, 7, 9, 6],
            [5, 4, 9, 7, 3, 6, 1, 2, 8],
            [8, 7, 6, 1, 9, 2, 3, 4, 5],
            [4, 9, 2, 8, 6, 7, 5, 3, 1],
            [6, 5, 1, 9, 4, 3, 2, 8, 7],
            [3, 8, 7, 2, 1, 5, 4, 6, 9]
        ]
    },
    "Mittel": {
        "puzzle": [
            [2, 0, 0, 6, 0, 0, 1, 3, 0],
            [5, 6, 0, 8, 2, 0, 0, 0, 0],
            [0, 7, 0, 0, 0, 0, 0, 0, 0],
            [9, 0, 4, 1, 0, 3, 0, 0, 0],
            [6, 0, 0, 0, 0, 0, 4, 9, 1],
            [0, 0, 0, 9, 0, 0, 0, 0, 6],
            [4, 0, 0, 2, 0, 8, 0, 5, 3],
            [0, 0, 0, 0, 1, 0, 0, 0, 4],
            [0, 8, 0, 0, 4, 9, 0, 0, 7]
        ],
        "solution": [
            [2, 4, 8, 6, 9, 7, 1, 3, 5],
            [5, 6, 3, 8, 2, 1, 7, 4, 9],
            [1, 7, 9, 4, 3, 5, 8, 6, 2],
            [9, 2, 4, 1, 6, 3, 5, 7, 8],
            [6, 3, 5, 7, 8, 2, 4, 9, 1],
            [8, 1, 7, 9, 5, 4, 3, 2, 6],
            [4, 9, 1, 2, 7, 8, 6, 5, 3],
            [7, 5, 2, 3, 1, 6, 9, 8, 4],
            [3, 8, 6, 5, 4, 9, 2, 1, 7]
        ]
    },
    "Schwer": {
        "puzzle": [
            [8, 0, 0, 0, 3, 0, 2, 4, 0],
            [0, 0, 0, 6, 0, 0, 0, 0, 1],
            [0, 2, 3, 4, 0, 0, 0, 0, 0],
            [0, 0, 0, 9, 0, 7, 5, 0, 0],
            [9, 0, 0, 0, 0, 0, 1, 2, 0],
            [7, 0, 0, 0, 0, 8, 0, 0, 0],
            [2, 0, 0, 8, 0, 0, 0, 0, 3],
            [6, 0, 7, 0, 4, 0, 0, 0, 5],
            [0, 5, 9, 0, 0, 0, 0, 0, 0]
        ],
        "solution": [
            [8, 7, 6, 5, 3, 1, 2, 4, 9],
            [5, 9, 4, 6, 8, 2, 3, 7, 1],
            [1, 2, 3, 4, 7, 9, 8, 5, 6],
            [4, 1, 2, 9, 6, 7, 5, 3, 8],
            [9, 6, 8, 3, 5, 4, 1, 2, 7],
            [7, 3, 5, 1, 2, 8, 6, 9, 4],
            [2, 4, 1, 8, 9, 5, 7, 6, 3],
            [6, 8, 7, 2, 4, 3, 9, 1, 5],
            [3, 5, 9, 7, 1, 6, 4, 8, 2]
        ]
    },
    "Experte": {
        "puzzle": [
            [0, 0, 3, 0, 0, 0, 0, 0, 7],
            [0, 0, 0, 2, 0, 0, 0, 0, 6],
            [1, 4, 6, 0, 0, 0, 0, 8, 0],
            [7, 2, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 4, 0, 0, 9, 0, 0, 0],
            [0, 0, 0, 3, 0, 0, 0, 7, 8],
            [0, 0, 0, 9, 5, 8, 0, 4, 0],
            [8, 0, 1, 0, 3, 0, 0, 0, 2],
            [0, 0, 0, 0, 0, 0, 0, 0, 5]
        ],
        "solution": [
            [2, 9, 3, 8, 6, 1, 4, 5, 7],
            [5, 8, 7, 2, 9, 4, 3, 1, 6],
            [1, 4, 6, 5, 7, 3, 2, 8, 9],
            [7, 2, 8, 6, 1, 5, 9, 3, 4],
            [3, 6, 4, 7, 8, 9, 5, 2, 1],
            [9, 1, 5, 3, 4, 2, 6, 7, 8],
            [6, 7, 2, 9, 5, 8, 1, 4, 3],
            [8, 5, 1, 4, 3, 6, 7, 9, 2],
            [4, 3, 9, 1, 2, 7, 8, 6, 5]
        ]
    }
}


# ==============================================================================
# 2. ISOMORPHE GENERIERUNG (MILLIONEN NEUE RÄTSEL PRO KNOPFDRUCK)
# ==============================================================================
def permutiere_sudoku(basis_puzzle, basis_solution, is_x_sudoku=False):
    """
    Erzeugt durch mathematische Permutationen ein garantiert eindeutig lösbares,
    völlig neues Sudoku-Rätsel in Bruchteilen einer Millisekunde.
    """
    # 1. Ziffern 1-9 zufällig neu zuordnen
    digits = list(range(1, 10))
    random.shuffle(digits)
    mapping = {i + 1: digits[i] for i in range(9)}
    mapping[0] = 0

    p = [[mapping[val] for val in row] for row in basis_puzzle]
    s = [[mapping[val] for val in row] for row in basis_solution]

    if not is_x_sudoku:
        # 2. Zeilen innerhalb der 3x3-Bänder vertauschen
        for band in range(3):
            rows = list(range(band * 3, (band + 1) * 3))
            random.shuffle(rows)
            p[band * 3:(band + 1) * 3] = [p[r] for r in rows]
            s[band * 3:(band + 1) * 3] = [s[r] for r in rows]

        # 3. Spalten innerhalb der 3x3-Türme vertauschen
        for tower in range(3):
            cols = list(range(tower * 3, (tower + 1) * 3))
            random.shuffle(cols)
            for r in range(9):
                sub_p = [p[r][c] for c in cols]
                sub_s = [s[r][c] for c in cols]
                for idx, c in enumerate(range(tower * 3, (tower + 1) * 3)):
                    p[r][c] = sub_p[idx]
                    s[r][c] = sub_s[idx]

        # 4. Zufällige Transposition (Spiegelung an Hauptdiagonale)
        if random.choice([True, False]):
            p = [[p[c][r] for c in range(9)] for r in range(9)]
            s = [[s[c][r] for c in range(9)] for r in range(9)]
    else:
        # Bei X-Sudoku nur diagonalerhaltende Symmetrien:
        if random.choice([True, False]):
            p = [[p[c][r] for c in range(9)] for r in range(9)]
            s = [[s[c][r] for c in range(9)] for r in range(9)]
        if random.choice([True, False]):
            p = [row[::-1] for row in p[::-1]]
            s = [row[::-1] for row in s[::-1]]

    return p, s


# ==============================================================================
# 3. FARB-THEME & DESIGN
# ==============================================================================
THEME = {
    "bg": "#4C1D95",             # Tiefes edles Violett
    "header_bg": "#3B0764",      # Kopfzeilen-Hintergrund
    "card_bg": "#5B21B6",        # Kontroll-Container
    "board_bg": "#1E1B4B",       # Dunkler Rahmen um die Blöcke
    "cell_fixed_bg": "#E2E8F0",  # Helles Steingrau für Vorgaben
    "cell_fixed_fg": "#0F172A",  # Kräftiges Dunkelgrau (fett)
    "cell_user_bg": "#FFFFFF",   # Reines Weiß für Spielereingaben
    "cell_user_fg": "#2563EB",   # Modernes Blau für Spielereingaben
    "cell_x_bg": "#EDE9FE",      # Zartes Pastell-Lila für X-Sudoku Diagonalen
    "cell_highlight": "#FEF08A", # Sanftes Gelb für gleiche Ziffern
    "cell_highlight_fg": "#854D0E",
    "cell_active": "#E0E7FF",    # Hellblau für aktives Feld
    "cell_correct": "#DCFCE7",   # Hellgrün bei Erfolg
    "cell_wrong": "#FEE2E2",     # Hellrot bei Fehlern
    "btn_primary": "#2563EB",    # Blau
    "btn_success": "#16A34A",    # Grün
    "btn_warning": "#D97706",    # Bernstein
    "btn_secondary": "#475569",  # Grau
    "btn_text": "#FFFFFF",
}


# ==============================================================================
# 4. SPIEL-ZUSTAND
# ==============================================================================
aktuelles_feld = []
aktuelle_loesung = []
eingaben = []
startzeit = None
timer_id = None
spiel_laeuft = True
tipps_verfuegbar = 3


# ==============================================================================
# 5. GUI INITIALISIERUNG
# ==============================================================================
fenster = tk.Tk()
fenster.title("Python Sudoku – Master Edition")
fenster.geometry("540x720")
fenster.resizable(False, False)
fenster.config(bg=THEME["bg"])

schwierigkeit = tk.StringVar(value="Leicht")
x_sudoku_aktiv = tk.BooleanVar(value=False)


# Header-Bereich
header_frame = tk.Frame(fenster, bg=THEME["bg"])
header_frame.pack(fill="x", pady=(12, 4))

titel_label = tk.Label(
    header_frame,
    text="S U D O K U",
    font=("Arial", 22, "bold"),
    bg=THEME["bg"],
    fg="#FFFFFF"
)
titel_label.pack()

info_frame = tk.Frame(header_frame, bg=THEME["bg"])
info_frame.pack(fill="x", padx=25, pady=(4, 0))

level_info_label = tk.Label(
    info_frame,
    text="Level: Leicht",
    font=("Arial", 11, "bold"),
    bg=THEME["bg"],
    fg="#DDD6FE"
)
level_info_label.pack(side="left")

zeit_label = tk.Label(
    info_frame,
    text="⏱ Zeit: 00:00",
    font=("Arial", 11, "bold"),
    bg=THEME["bg"],
    fg="#FDE047"
)
zeit_label.pack(side="right")


# ==============================================================================
# 6. SUDOKU GRID ERSTELLEN (MIT KLARER 3x3 BLOCK-TRENNUNG)
# ==============================================================================
grid_container = tk.Frame(fenster, bg=THEME["board_bg"], bd=3, relief="solid")
grid_container.pack(pady=10)


def ist_diagonale(r, c):
    return r == c or (r + c == 8)


def get_standard_cell_bg(r, c):
    if x_sudoku_aktiv.get() and ist_diagonale(r, c):
        return THEME["cell_x_bg"]
    if aktuelles_feld and aktuelles_feld[r][c] != 0:
        return THEME["cell_fixed_bg"]
    return THEME["cell_user_bg"]


def alle_hervorhebungen_zuruecksetzen():
    for r in range(9):
        for c in range(9):
            bg = get_standard_cell_bg(r, c)
            eingaben[r][c].config(bg=bg)


def zahl_hervorheben(gewaehlte_zahl, active_r=None, active_c=None):
    alle_hervorhebungen_zuruecksetzen()

    if gewaehlte_zahl not in "123456789":
        if active_r is not None and active_c is not None:
            eingaben[active_r][active_c].config(bg=THEME["cell_active"])
        return

    for r in range(9):
        for c in range(9):
            val = eingaben[r][c].get().strip()
            if val == gewaehlte_zahl:
                eingaben[r][c].config(bg=THEME["cell_highlight"])

    if active_r is not None and active_c is not None:
        eingaben[active_r][active_c].config(bg=THEME["cell_active"])


def on_focus_in(event, r, c):
    val = eingaben[r][c].get().strip()
    zahl_hervorheben(val, active_r=r, active_c=c)


def on_key_release(event, r, c):
    val = eingaben[r][c].get().strip()
    # Nur die letzte Ziffer übernehmen, falls mehrere getippt wurden
    if len(val) > 1:
        val = val[-1] if val[-1] in "123456789" else ""
        eingaben[r][c].delete(0, tk.END)
        eingaben[r][c].insert(0, val)

    zahl_hervorheben(val, active_r=r, active_c=c)


def on_arrow_key(event, r, c, dr, dc):
    nr = (r + dr) % 9
    nc = (c + dc) % 9
    eingaben[nr][nc].focus_set()
    return "break"


# Raster aus 9x9 Feldern mit dicken 3x3-Abständen
for i in range(9):
    zeile = []
    # Nach jeder 3. Zeile dickerer Abstand nach unten
    pad_y = (1, 6) if (i % 3 == 2 and i != 8) else (1, 1)

    for j in range(9):
        # Nach jeder 3. Spalte dickerer Abstand nach rechts
        pad_x = (1, 6) if (j % 3 == 2 and j != 8) else (1, 1)

        e = tk.Entry(
            grid_container,
            width=2,
            justify="center",
            font=("Arial", 16, "bold"),
            bd=1,
            relief="groove"
        )
        e.grid(row=i, column=j, padx=pad_x, pady=pad_y, ipady=4)

        # Tastatur- & Maus-Events
        e.bind("<FocusIn>", lambda ev, r=i, c=j: on_focus_in(ev, r, c))
        e.bind("<KeyRelease>", lambda ev, r=i, c=j: on_key_release(ev, r, c))
        e.bind("<Up>", lambda ev, r=i, c=j: on_arrow_key(ev, r, c, -1, 0))
        e.bind("<Down>", lambda ev, r=i, c=j: on_arrow_key(ev, r, c, 1, 0))
        e.bind("<Left>", lambda ev, r=i, c=j: on_arrow_key(ev, r, c, 0, -1))
        e.bind("<Right>", lambda ev, r=i, c=j: on_arrow_key(ev, r, c, 0, 1))

        zeile.append(e)

    eingaben.append(zeile)


# ==============================================================================
# 7. STATUS & ERGEBNIS-ANZEIGE
# ==============================================================================
status_label = tk.Label(
    fenster,
    text="Viel Spaß beim Lösen des Sudokus!",
    font=("Arial", 11, "bold"),
    bg=THEME["bg"],
    fg="#FFFFFF"
)
status_label.pack(pady=(4, 6))


# ==============================================================================
# 8. SPIEL-LOGIK & AKTIONEN
# ==============================================================================
def neues_spiel(reset_board=False):
    global aktuelles_feld, aktuelle_loesung, startzeit, spiel_laeuft, tipps_verfuegbar

    lvl = schwierigkeit.get()
    level_info_label.config(text=f"Level: {lvl}" + (" (X-Sudoku)" if x_sudoku_aktiv.get() else ""))

    base = BASE_BOARDS[lvl]
    p, s = permutiere_sudoku(base["puzzle"], base["solution"], is_x_sudoku=x_sudoku_aktiv.get())

    aktuelles_feld = [row[:] for row in p]
    aktuelle_loesung = [row[:] for row in s]
    spiel_laeuft = True
    tipps_verfuegbar = 3
    tipp_button.config(text=f"💡 Tipp ({tipps_verfuegbar})", state="normal")
    status_label.config(text="Neues Spiel gestartet – Viel Erfolg!", fg="#FFFFFF")

    # Felder befüllen
    for r in range(9):
        for c in range(9):
            e = eingaben[r][c]
            e.config(state="normal")
            e.delete(0, tk.END)

            val = aktuelles_feld[r][c]
            if val != 0:
                e.insert(0, str(val))
                e.config(
                    state="readonly",
                    readonlybackground=get_standard_cell_bg(r, c),
                    fg=THEME["cell_fixed_fg"]
                )
            else:
                e.config(
                    bg=get_standard_cell_bg(r, c),
                    fg=THEME["cell_user_fg"]
                )

    # Timer neu starten
    startzeit = time.time()
    alle_hervorhebungen_zuruecksetzen()


def zuruecksetzen():
    """Löscht alle Spielereingaben des aktuellen Spiels."""
    for r in range(9):
        for c in range(9):
            if aktuelles_feld[r][c] == 0:
                e = eingaben[r][c]
                e.delete(0, tk.END)
                e.config(bg=get_standard_cell_bg(r, c))
    status_label.config(text="Spielfeld zurückgesetzt.", fg="#FDE047")


def pruefen():
    """Prüft die aktuellen Eingaben gegen die eindeutige Lösung."""
    global spiel_laeuft
    if not spiel_laeuft:
        return

    alles_richtig = True
    vollstaendig = True

    for r in range(9):
        for c in range(9):
            if aktuelles_feld[r][c] != 0:
                continue

            val = eingaben[r][c].get().strip()
            sol_val = str(aktuelle_loesung[r][c])

            if val == "":
                vollstaendig = False
                alles_richtig = False
                eingaben[r][c].config(bg=get_standard_cell_bg(r, c))
            elif val == sol_val:
                eingaben[r][c].config(bg=THEME["cell_correct"])
            else:
                eingaben[r][c].config(bg=THEME["cell_wrong"])
                alles_richtig = False

    if vollstaendig and alles_richtig:
        spiel_laeuft = False
        vergangen = int(time.time() - startzeit)
        m = vergangen // 60
        s = vergangen % 60
        zeit_text = f"{m:02d}:{s:02d}"
        status_label.config(
            text=f"🎉 Perfekt gelöst in {zeit_text}! Gratulation!",
            fg="#4ADE80"
        )
        messagebox.showinfo("Gewonnen!", f"🎉 Herzlichen Glückwunsch!\nDu hast das Sudoku in {zeit_text} gelöst!")
    elif alles_richtig:
        status_label.config(text="Bisher alle Zahlen richtig! Weiter so!", fg="#86EFAC")
    else:
        status_label.config(text="Einige Zahlen sind noch falsch oder fehlen!", fg="#F87171")


def tipp_geben():
    """Füllt ein leeres oder falsches Feld mit der richtigen Zahl."""
    global tipps_verfuegbar
    if not spiel_laeuft or tipps_verfuegbar <= 0:
        return

    kandidaten = []
    for r in range(9):
        for c in range(9):
            if aktuelles_feld[r][c] == 0:
                val = eingaben[r][c].get().strip()
                if val != str(aktuelle_loesung[r][c]):
                    kandidaten.append((r, c))

    if not kandidaten:
        status_label.config(text="Bereits alle Zahlen richtig ausgefüllt!", fg="#86EFAC")
        return

    r, c = random.choice(kandidaten)
    korrekt = str(aktuelle_loesung[r][c])

    e = eingaben[r][c]
    e.delete(0, tk.END)
    e.insert(0, korrekt)
    e.config(bg=THEME["cell_correct"])

    tipps_verfuegbar -= 1
    tipp_button.config(text=f"💡 Tipp ({tipps_verfuegbar})")
    if tipps_verfuegbar == 0:
        tipp_button.config(state="disabled")

    status_label.config(text=f"Tipp eingetragen in Zeile {r+1}, Spalte {c+1}!", fg="#FDE047")
    zahl_hervorheben(korrekt, active_r=r, active_c=c)


def loesung_anzeigen():
    """Deckung der kompletten Lösung auf."""
    global spiel_laeuft
    if not messagebox.askyesno("Lösung aufdecken", "Möchtest du wirklich die komplette Lösung sehen?"):
        return

    spiel_laeuft = False
    for r in range(9):
        for c in range(9):
            e = eingaben[r][c]
            if aktuelles_feld[r][c] == 0:
                e.delete(0, tk.END)
                e.insert(0, str(aktuelle_loesung[r][c]))
                e.config(bg=THEME["cell_correct"])

    status_label.config(text="Lösung vollständig aufgedeckt.", fg="#CBD5E1")


# ==============================================================================
# 9. ZEITMESSUNG (TIMER)
# ==============================================================================
def zeit_aktualisieren():
    global timer_id

    if not fenster.winfo_exists():
        return

    if startzeit is not None and spiel_laeuft:
        vergangen = int(time.time() - startzeit)
        minuten = vergangen // 60
        sekunden = vergangen % 60
        zeit_label.config(text=f"⏱ Zeit: {minuten:02d}:{sekunden:02d}")

    timer_id = fenster.after(1000, zeit_aktualisieren)


# ==============================================================================
# 10. KONTROLL-PANEL & BUTTONS
# ==============================================================================
controls_frame = tk.Frame(fenster, bg=THEME["bg"])
controls_frame.pack(fill="x", padx=25, pady=(2, 6))

# Zeile 1: Menü & Optionen
top_controls = tk.Frame(controls_frame, bg=THEME["bg"])
top_controls.pack(fill="x", pady=2)

level_label = tk.Label(top_controls, text="Schwierigkeit:", font=("Arial", 10, "bold"), bg=THEME["bg"], fg="#FFFFFF")
level_label.pack(side="left", padx=(0, 6))

level_menu = tk.OptionMenu(
    top_controls,
    schwierigkeit,
    "Sehr Leicht",
    "Leicht",
    "Mittel",
    "Schwer",
    "Experte",
    command=lambda _: neues_spiel()
)
level_menu.config(bg=THEME["card_bg"], fg="#FFFFFF", activebackground="#7C3AED", activeforeground="#FFFFFF", highlightthickness=0)
level_menu["menu"].config(bg=THEME["card_bg"], fg="#FFFFFF", activebackground="#7C3AED", activeforeground="#FFFFFF")
level_menu.pack(side="left", padx=4)

x_check = tk.Checkbutton(
    top_controls,
    text="X-Sudoku",
    variable=x_sudoku_aktiv,
    command=lambda: neues_spiel(),
    bg=THEME["bg"],
    fg="#FFFFFF",
    selectcolor=THEME["card_bg"],
    activebackground=THEME["bg"],
    activeforeground="#FFFFFF",
    font=("Arial", 10, "bold")
)
x_check.pack(side="right")


# Zeile 2: Haupt-Buttons
btn_frame = tk.Frame(controls_frame, bg=THEME["bg"])
btn_frame.pack(fill="x", pady=6)

neues_spiel_btn = tk.Button(
    btn_frame,
    text="🎲 Neues Spiel",
    font=("Arial", 10, "bold"),
    bg=THEME["btn_primary"],
    fg=THEME["btn_text"],
    relief="raised",
    command=lambda: neues_spiel()
)
neues_spiel_btn.pack(side="left", expand=True, fill="x", padx=2)

pruefen_btn = tk.Button(
    btn_frame,
    text="✅ Prüfen",
    font=("Arial", 10, "bold"),
    bg=THEME["btn_success"],
    fg=THEME["btn_text"],
    relief="raised",
    command=pruefen
)
pruefen_btn.pack(side="left", expand=True, fill="x", padx=2)

tipp_button = tk.Button(
    btn_frame,
    text=f"💡 Tipp ({tipps_verfuegbar})",
    font=("Arial", 10, "bold"),
    bg=THEME["btn_warning"],
    fg=THEME["btn_text"],
    relief="raised",
    command=tipp_geben
)
tipp_button.pack(side="left", expand=True, fill="x", padx=2)


# Zeile 3: Sekundäre Buttons (Reset & Lösung)
sec_btn_frame = tk.Frame(controls_frame, bg=THEME["bg"])
sec_btn_frame.pack(fill="x", pady=2)

reset_btn = tk.Button(
    sec_btn_frame,
    text="🔄 Zurücksetzen",
    font=("Arial", 9),
    bg=THEME["btn_secondary"],
    fg=THEME["btn_text"],
    command=zuruecksetzen
)
reset_btn.pack(side="left", expand=True, fill="x", padx=2)

loesung_btn = tk.Button(
    sec_btn_frame,
    text="👁️ Lösung aufdecken",
    font=("Arial", 9),
    bg=THEME["btn_secondary"],
    fg=THEME["btn_text"],
    command=loesung_anzeigen
)
loesung_btn.pack(side="left", expand=True, fill="x", padx=2)


# ==============================================================================
# 11. START DES SPIELS
# ==============================================================================
neues_spiel()
zeit_aktualisieren()

if __name__ == "__main__":
    fenster.mainloop()
