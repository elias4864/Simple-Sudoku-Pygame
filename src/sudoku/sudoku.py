import datetime
import json
import os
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
# 2. FARB-THEMES (DYNAMISCH UMSCHALTBAR)
# ==============================================================================
THEMES = {
    "👑 Königs-Violett": {
        "bg": "#4C1D95",
        "header_bg": "#3B0764",
        "card_bg": "#5B21B6",
        "board_bg": "#1E1B4B",
        "cell_fixed_bg": "#E2E8F0",
        "cell_fixed_fg": "#0F172A",
        "cell_user_bg": "#FFFFFF",
        "cell_user_fg": "#2563EB",
        "cell_x_bg": "#EDE9FE",
        "cell_highlight": "#FEF08A",
        "cell_active": "#E0E7FF",
        "cell_correct": "#DCFCE7",
        "cell_wrong": "#FEE2E2",
        "btn_primary": "#2563EB",
        "btn_success": "#16A34A",
        "btn_warning": "#D97706",
        "btn_secondary": "#475569",
        "btn_arcade": "#E11D48",
        "btn_text": "#FFFFFF",
        "fg": "#FFFFFF",
        "sub_fg": "#DDD6FE"
    },
    "🌙 Dunkelmodus": {
        "bg": "#0F172A",
        "header_bg": "#020617",
        "card_bg": "#1E293B",
        "board_bg": "#020617",
        "cell_fixed_bg": "#334155",
        "cell_fixed_fg": "#F8FAFC",
        "cell_user_bg": "#1E293B",
        "cell_user_fg": "#38BDF8",
        "cell_x_bg": "#312E81",
        "cell_highlight": "#B45309",
        "cell_active": "#0284C7",
        "cell_correct": "#14532D",
        "cell_wrong": "#7F1D1D",
        "btn_primary": "#0284C7",
        "btn_success": "#15803D",
        "btn_warning": "#D97706",
        "btn_secondary": "#334155",
        "btn_arcade": "#E11D48",
        "btn_text": "#FFFFFF",
        "fg": "#F8FAFC",
        "sub_fg": "#94A3B8"
    },
    "📰 Klassisch Hell": {
        "bg": "#F8FAFC",
        "header_bg": "#E2E8F0",
        "card_bg": "#E2E8F0",
        "board_bg": "#475569",
        "cell_fixed_bg": "#E2E8F0",
        "cell_fixed_fg": "#0F172A",
        "cell_user_bg": "#FFFFFF",
        "cell_user_fg": "#1D4ED8",
        "cell_x_bg": "#F1F5F9",
        "cell_highlight": "#FEF08A",
        "cell_active": "#DBEAFE",
        "cell_correct": "#DCFCE7",
        "cell_wrong": "#FEE2E2",
        "btn_primary": "#2563EB",
        "btn_success": "#16A34A",
        "btn_warning": "#D97706",
        "btn_secondary": "#64748B",
        "btn_arcade": "#DC2626",
        "btn_text": "#FFFFFF",
        "fg": "#0F172A",
        "sub_fg": "#475569"
    },
    "🌲 Smaragdgrün": {
        "bg": "#064E3B",
        "header_bg": "#022C22",
        "card_bg": "#065F46",
        "board_bg": "#022C22",
        "cell_fixed_bg": "#D1FAE5",
        "cell_fixed_fg": "#064E3B",
        "cell_user_bg": "#FFFFFF",
        "cell_user_fg": "#047857",
        "cell_x_bg": "#ECFDF5",
        "cell_highlight": "#FEF08A",
        "cell_active": "#A7F3D0",
        "cell_correct": "#BBF7D0",
        "cell_wrong": "#FECACA",
        "btn_primary": "#059669",
        "btn_success": "#10B981",
        "btn_warning": "#D97706",
        "btn_secondary": "#047857",
        "btn_arcade": "#E11D48",
        "btn_text": "#FFFFFF",
        "fg": "#FFFFFF",
        "sub_fg": "#A7F3D0"
    },

"🌊 Blau": {
        "bg": "#0F172A",
        "header_bg": "#1E3A8A",
        "card_bg": "#1D4ED8",
        "board_bg": "#1E3A8A",
        "cell_fixed_bg": "#DBEAFE",
        "cell_fixed_fg": "#1E3A8A",
        "cell_user_bg": "#FFFFFF",
        "cell_user_fg": "#2563EB",
        "cell_x_bg": "#EFF6FF",
        "cell_highlight": "#FEF08A",
        "cell_active": "#93C5FD",
        "cell_correct": "#BBF7D0",
        "cell_wrong": "#FECACA",
        "btn_primary": "#2563EB",
        "btn_success": "#10B981",
        "btn_warning": "#D97706",
        "btn_secondary": "#1D4ED8",
        "btn_arcade": "#E11D48",
        "btn_text": "#FFFFFF",
        "fg": "#FFFFFF",
        "sub_fg": "#BFDBFE"
    },



}

AKTIVES_THEME = "👑 Königs-Violett"
SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "spielstand.json")

# ==============================================================================
# 3. SPIEL-ZUSTAND
# ==============================================================================
aktuelles_feld = []
aktuelle_loesung = []
eingaben = []
aktive_zelle = (0, 0)

# Undo & Redo Stacks
undo_stack = []
redo_stack = []

# Spiel-Modi: "Normal", "Time Attack", "Zeitungs-Löser"
aktueller_modus = "Normal"
arcade_restzeit = 90
startzeit = None
timer_id = None
spiel_laeuft = True
tipps_verfuegbar = 3


# ==============================================================================
# 4. MATHEMATISCHE GENERIERUNG & SOLVER
# ==============================================================================
def permutiere_sudoku(basis_puzzle, basis_solution, is_x_sudoku=False, rng=None):
    if rng is None:
        rng = random.Random()

    digits = list(range(1, 10))
    rng.shuffle(digits)
    mapping = {i + 1: digits[i] for i in range(9)}
    mapping[0] = 0

    p = [[mapping[val] for val in row] for row in basis_puzzle]
    s = [[mapping[val] for val in row] for row in basis_solution]

    if not is_x_sudoku:
        for band in range(3):
            rows = list(range(band * 3, (band + 1) * 3))
            rng.shuffle(rows)
            p[band * 3:(band + 1) * 3] = [p[r] for r in rows]
            s[band * 3:(band + 1) * 3] = [s[r] for r in rows]

        for tower in range(3):
            cols = list(range(tower * 3, (tower + 1) * 3))
            rng.shuffle(cols)
            for r in range(9):
                sub_p = [p[r][c] for c in cols]
                sub_s = [s[r][c] for c in cols]
                for idx, c in enumerate(range(tower * 3, (tower + 1) * 3)):
                    p[r][c] = sub_p[idx]
                    s[r][c] = sub_s[idx]

        if rng.choice([True, False]):
            p = [[p[c][r] for c in range(9)] for r in range(9)]
            s = [[s[c][r] for c in range(9)] for r in range(9)]
    else:
        if rng.choice([True, False]):
            p = [[p[c][r] for c in range(9)] for r in range(9)]
            s = [[s[c][r] for c in range(9)] for r in range(9)]
        if rng.choice([True, False]):
            p = [row[::-1] for row in p[::-1]]
            s = [row[::-1] for row in s[::-1]]

    return p, s


def ist_gueltig_solver(grid, r, c, val):
    for i in range(9):
        if grid[r][i] == val or grid[i][c] == val:
            return False
    br, bc = (r // 3) * 3, (c // 3) * 3
    for i in range(3):
        for j in range(3):
            if grid[br + i][bc + j] == val:
                return False
    return True


def solve_backtracking(grid):
    for r in range(9):
        for c in range(9):
            if grid[r][c] == 0:
                for val in range(1, 10):
                    if ist_gueltig_solver(grid, r, c, val):
                        grid[r][c] = val
                        if solve_backtracking(grid):
                            return True
                        grid[r][c] = 0
                return False
    return True


# ==============================================================================
# 5. GUI INITIALISIERUNG
# ==============================================================================
fenster = tk.Tk()
fenster.title("Python Sudoku – Master Pro Edition")
fenster.geometry("580x860")
fenster.minsize(560, 820)

schwierigkeit = tk.StringVar(value="Leicht")
x_sudoku_aktiv = tk.BooleanVar(value=False)
theme_var = tk.StringVar(value=AKTIVES_THEME)

# Header
header_frame = tk.Frame(fenster)
header_frame.pack(fill="x", pady=(10, 2))

top_row = tk.Frame(header_frame)
top_row.pack(fill="x", padx=16)

titel_label = tk.Label(top_row, text="S U D O K U", font=("Arial", 22, "bold"))
titel_label.pack(side="left")

theme_menu = tk.OptionMenu(top_row, theme_var, *THEMES.keys(), command=lambda t: theme_wechseln(t))
theme_menu.config(font=("Arial", 9, "bold"), highlightthickness=0)
theme_menu.pack(side="right")

info_frame = tk.Frame(header_frame)
info_frame.pack(fill="x", padx=16, pady=(4, 0))

level_info_label = tk.Label(info_frame, text="Level: Leicht", font=("Arial", 11, "bold"))
level_info_label.pack(side="left")

modus_badge = tk.Label(info_frame, text="[Klassisch]", font=("Arial", 10, "bold"))
modus_badge.pack(side="left", padx=8)

zeit_label = tk.Label(info_frame, text="⏱ Zeit: 00:00", font=("Arial", 11, "bold"))
zeit_label.pack(side="right")

# Grid
grid_container = tk.Frame(fenster, bd=3, relief="solid")
grid_container.pack(pady=(6, 4))


# ==============================================================================
# 6. GRID HILFSFUNKTIONEN & EVENTS
# ==============================================================================
def ist_diagonale(r, c):
    return r == c or (r + c == 8)


def get_cell_base_bg(r, c):
    thm = THEMES[theme_var.get()]
    if x_sudoku_aktiv.get() and ist_diagonale(r, c):
        return thm["cell_x_bg"]
    if aktueller_modus != "Zeitungs-Löser" and aktuelles_feld and aktuelles_feld[r][c] != 0:
        return thm["cell_fixed_bg"]
    return thm["cell_user_bg"]


def alle_hervorhebungen_zuruecksetzen():
    for r in range(9):
        for c in range(9):
            bg = get_cell_base_bg(r, c)
            eingaben[r][c].config(bg=bg)


def zahl_hervorheben(gewaehlte_zahl, active_r=None, active_c=None):
    alle_hervorhebungen_zuruecksetzen()
    thm = THEMES[theme_var.get()]

    if gewaehlte_zahl and gewaehlte_zahl in "123456789":
        for r in range(9):
            for c in range(9):
                if eingaben[r][c].get().strip() == gewaehlte_zahl:
                    eingaben[r][c].config(bg=thm["cell_highlight"])

    if active_r is not None and active_c is not None:
        eingaben[active_r][active_c].config(bg=thm["cell_active"])


def restzaehler_aktualisieren():
    """Aktualisiert die Buttons im NumPad mit der Anzahl der fehlenden Zahlen."""
    gezaehlt = {str(n): 0 for n in range(1, 10)}
    for r in range(9):
        for c in range(9):
            v = eingaben[r][c].get().strip()
            if v in gezaehlt:
                gezaehlt[v] += 1

    thm = THEMES[theme_var.get()]
    for n in range(1, 10):
        s = str(n)
        uebrig = max(0, 9 - gezaehlt[s])
        btn = numpad_buttons[n - 1]
        if uebrig == 0:
            btn.config(text=f"{n} ✔", bg=thm["cell_correct"], fg="#065F46", state="normal")
        else:
            btn.config(text=f"{n} ({uebrig})", bg=thm["card_bg"], fg=thm["btn_text"], state="normal")


def on_focus_in(event, r, c):
    global aktive_zelle
    aktive_zelle = (r, c)
    val = eingaben[r][c].get().strip()
    zahl_hervorheben(val, active_r=r, active_c=c)


def on_entry_change(r, c, old_val, new_val):
    if old_val != new_val:
        undo_stack.append((r, c, old_val, new_val))
        redo_stack.clear()
        restzaehler_aktualisieren()


def on_key_release(event, r, c):
    global aktive_zelle
    aktive_zelle = (r, c)
    raw = eingaben[r][c].get().strip()
    filtered = raw[-1] if raw and raw[-1] in "123456789" else ""

    if raw != filtered:
        eingaben[r][c].delete(0, tk.END)
        eingaben[r][c].insert(0, filtered)

    zahl_hervorheben(filtered, active_r=r, active_c=c)
    restzaehler_aktualisieren()


def on_arrow_key(event, r, c, dr, dc):
    global aktive_zelle
    nr = (r + dr) % 9
    nc = (c + dc) % 9
    aktive_zelle = (nr, nc)
    eingaben[nr][nc].focus_set()
    return "break"


# Raster aus 9x9 Feldern mit 3x3-Abständen
for i in range(9):
    zeile = []
    pad_y = (1, 6) if (i % 3 == 2 and i != 8) else (1, 1)

    for j in range(9):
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

        e.bind("<FocusIn>", lambda ev, r=i, c=j: on_focus_in(ev, r, c))
        e.bind("<KeyRelease>", lambda ev, r=i, c=j: on_key_release(ev, r, c))
        e.bind("<Up>", lambda ev, r=i, c=j: on_arrow_key(ev, r, c, -1, 0))
        e.bind("<Down>", lambda ev, r=i, c=j: on_arrow_key(ev, r, c, 1, 0))
        e.bind("<Left>", lambda ev, r=i, c=j: on_arrow_key(ev, r, c, 0, -1))
        e.bind("<Right>", lambda ev, r=i, c=j: on_arrow_key(ev, r, c, 0, 1))

        zeile.append(e)

    eingaben.append(zeile)


# ==============================================================================
# 7. NUMPAD MIT RESTZÄHLER & UNDO/REDO
# ==============================================================================
numpad_frame = tk.Frame(fenster)
numpad_frame.pack(fill="x", padx=16, pady=(2, 4))

numpad_buttons = []


def numpad_klick(digit_str):
    r, c = aktive_zelle
    e = eingaben[r][c]

    # Im Zeitungs-Löser immer editierbar, sonst nur bei Nicht-Vorgaben
    if aktueller_modus == "Zeitungs-Löser" or aktuelles_feld[r][c] == 0:
        old_val = e.get().strip()
        new_val = digit_str if old_val != digit_str else ""
        e.config(state="normal")
        e.delete(0, tk.END)
        e.insert(0, new_val)
        on_entry_change(r, c, old_val, new_val)

    zahl_hervorheben(digit_str, active_r=r, active_c=c)
    restzaehler_aktualisieren()


for n in range(1, 10):
    btn = tk.Button(
        numpad_frame,
        text=f"{n} (9)",
        font=("Arial", 9, "bold"),
        relief="raised",
        bd=1,
        command=lambda d=str(n): numpad_klick(d)
    )
    btn.pack(side="left", expand=True, fill="x", padx=1)
    numpad_buttons.append(btn)


# Status-Label
status_label = tk.Label(
    fenster,
    text="Viel Spaß beim Lösen des SUdokus!",
    font=("Arial", 11, "bold")
)
status_label.pack(pady=(2, 4))


# ==============================================================================
# 8. UNDO & REDO LOGIK
# ==============================================================================
def undo_zug(event=None):
    if not undo_stack:
        return
    r, c, old_val, new_val = undo_stack.pop()
    redo_stack.append((r, c, old_val, new_val))
    e = eingaben[r][c]
    e.config(state="normal")
    e.delete(0, tk.END)
    e.insert(0, old_val)
    zahl_hervorheben(old_val, active_r=r, active_c=c)
    restzaehler_aktualisieren()
    status_label.config(text="Zug rückgängig gemacht (Undo).", fg="#FDE047")


def redo_zug(event=None):
    if not redo_stack:
        return
    r, c, old_val, new_val = redo_stack.pop()
    undo_stack.append((r, c, old_val, new_val))
    e = eingaben[r][c]
    e.config(state="normal")
    e.delete(0, tk.END)
    e.insert(0, new_val)
    zahl_hervorheben(new_val, active_r=r, active_c=c)
    restzaehler_aktualisieren()
    status_label.config(text="Zug wiederhergestellt (Redo).", fg="#FDE047")


fenster.bind("<Control-z>", undo_zug)
fenster.bind("<Control-y>", redo_zug)


# ==============================================================================
# 9. SPIEL-AKTIONEN & STEUERUNG
# ==============================================================================
def neues_spiel(seed=None):
    global aktuelles_feld, aktuelle_loesung, startzeit, spiel_laeuft, tipps_verfuegbar
    global arcade_restzeit

    undo_stack.clear()
    redo_stack.clear()
    spiel_laeuft = True
    tipps_verfuegbar = 3
    tipp_button.config(text=f"💡 Tipp ({tipps_verfuegbar})", state="normal")

    lvl = schwierigkeit.get()
    rng = random.Random(seed) if seed is not None else None

    level_info_label.config(text=f"Level: {lvl}" + (" (X-Sudoku)" if x_sudoku_aktiv.get() else ""))

    base = BASE_BOARDS[lvl]
    p, s = permutiere_sudoku(base["puzzle"], base["solution"], is_x_sudoku=x_sudoku_aktiv.get(), rng=rng)

    aktuelles_feld = [row[:] for row in p]
    aktuelle_loesung = [row[:] for row in s]

    thm = THEMES[theme_var.get()]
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
                    readonlybackground=get_cell_base_bg(r, c),
                    fg=thm["cell_fixed_fg"]
                )
            else:
                e.config(
                    bg=get_cell_base_bg(r, c),
                    fg=thm["cell_user_fg"]
                )

    startzeit = time.time()
    if aktueller_modus == "Time Attack":
        arcade_restzeit = 90
        zeit_label.config(text=f"⏱ {arcade_restzeit}s", fg="#F87171")
        modus_badge.config(text="[⏱️ Time Attack]", fg="#F43F5E")
    else:
        modus_badge.config(text="[Klassisch]", fg=thm["sub_fg"])

    alle_hervorhebungen_zuruecksetzen()
    restzaehler_aktualisieren()
    status_label.config(text="Neues Spiel gestartet – Viel Erfolg!", fg=thm["fg"])


def tages_raetsel():
    """Generiert das weltweite Tages-Rätsel basierend auf dem heutigen Datum."""
    global aktueller_modus
    aktueller_modus = "Normal"
    today_int = int(datetime.date.today().strftime("%Y%m%d"))
    today_str = datetime.date.today().strftime("%d.%m.%Y")
    neues_spiel(seed=today_int)
    modus_badge.config(text=f"[📅 Tages-Rätsel {today_str}]", fg="#FBBF24")
    status_label.config(text=f"Tages-Rätsel vom {today_str} geladen!", fg="#FDE047")


def time_attack_umschalten():
    """Schaltet den Arcade Time-Attack Modus ein oder aus."""
    global aktueller_modus
    if aktueller_modus == "Time Attack":
        aktueller_modus = "Normal"
        status_label.config(text="Modus auf Klassisch gewechselt.")
    else:
        aktueller_modus = "Time Attack"
        status_label.config(text="⏱️ Time Attack aktiviert: 90 Sekunden Startzeit!")
    neues_spiel()


def custom_solver_modus():
    """Schaltet das Spielfeld in den Zeitungs-Löser-Modus frei."""
    global aktueller_modus, spiel_laeuft
    aktueller_modus = "Zeitungs-Löser"
    spiel_laeuft = False
    undo_stack.clear()
    redo_stack.clear()

    modus_badge.config(text="[📰 Zeitungs-Löser]", fg="#38BDF8")
    status_label.config(
        text="Trage Ziffern aus deiner Zeitung ein & klicke 'Lösen'!",
        fg="#38BDF8"
    )

    thm = THEMES[theme_var.get()]
    for r in range(9):
        for c in range(9):
            e = eingaben[r][c]
            e.config(state="normal")
            e.delete(0, tk.END)
            e.config(bg=thm["cell_user_bg"], fg=thm["cell_user_fg"])

    zeit_label.config(text="Lösemodus")
    restzaehler_aktualisieren()


def custom_sudoku_loesen():
    """Löst das vom Benutzer eingegebene Rätsel per Backtracking."""
    if aktueller_modus != "Zeitungs-Löser":
        custom_solver_modus()
        return

    # 1. Grid auslesen & auf Vorab-Konflikte prüfen
    grid = [[0] * 9 for _ in range(9)]
    for r in range(9):
        for c in range(9):
            txt = eingaben[r][c].get().strip()
            if txt and txt in "123456789":
                val = int(txt)
                if not ist_gueltig_solver(grid, r, c, val):
                    messagebox.showerror(
                        "Ungültige Eingabe",
                        f"Konflikt in Zeile {r + 1}, Spalte {c + 1} mit Zahl {val}!"
                    )
                    return
                grid[r][c] = val

    # 2. Backtracking ausführen
    kopie = [row[:] for row in grid]
    erfolg = solve_backtracking(kopie)

    if not erfolg:
        messagebox.showerror("Nicht lösbar", "Für dieses Sudoku existiert keine gültige Lösung!")
        return

    thm = THEMES[theme_var.get()]
    for r in range(9):
        for c in range(9):
            e = eingaben[r][c]
            e.config(state="normal")
            e.delete(0, tk.END)
            e.insert(0, str(kopie[r][c]))
            if grid[r][c] != 0:
                e.config(bg=thm["cell_fixed_bg"], fg=thm["cell_fixed_fg"], state="readonly")
            else:
                e.config(bg=thm["cell_correct"], fg="#065F46")

    status_label.config(text="✨ Rätsel erfolgreich per Backtracking gelöst!", fg="#4ADE80")
    restzaehler_aktualisieren()


def pruefen():
    global spiel_laeuft, arcade_restzeit
    if not spiel_laeuft:
        return

    alles_richtig = True
    vollstaendig = True
    thm = THEMES[theme_var.get()]

    for r in range(9):
        for c in range(9):
            if aktuelles_feld[r][c] != 0:
                continue

            val = eingaben[r][c].get().strip()
            sol_val = str(aktuelle_loesung[r][c])

            if val == "":
                vollstaendig = False
                alles_richtig = False
                eingaben[r][c].config(bg=get_cell_base_bg(r, c))
            elif val == sol_val:
                eingaben[r][c].config(bg=thm["cell_correct"])
            else:
                eingaben[r][c].config(bg=thm["cell_wrong"])
                alles_richtig = False

    if vollstaendig and alles_richtig:
        spiel_laeuft = False
        vergangen = int(time.time() - startzeit)
        m, s = vergangen // 60, vergangen % 60
        zeit_text = f"{m:02d}:{s:02d}"
        status_label.config(text=f"🎉 Du hast das Sudoku perfekt gelöst in {zeit_text}! Gratulation!", fg="#4ADE80")
        messagebox.showinfo("Gewonnen!", f"🎉 Herzlichen Glückwunsch!\nDu hast das Sudoku in {zeit_text} gelöst!")
    elif alles_richtig:
        if aktueller_modus == "Time Attack":
            arcade_restzeit += 10
            status_label.config(text="Bisher alles richtig! +10s Zeitbonus!", fg="#4ADE80")
        else:
            status_label.config(text="Bisher alle Zahlen richtig! Weiter so!", fg="#86EFAC")
    else:
        if aktueller_modus == "Time Attack":
            arcade_restzeit = max(1, arcade_restzeit - 15)
            status_label.config(text="Fehler entdeckt! -15s Zeitstrafe!", fg="#F87171")
        else:
            status_label.config(text="Einige Zahlen sind noch falsch oder fehlen!", fg="#F87171")


def tipp_geben():
    global tipps_verfuegbar
    if not spiel_laeuft or tipps_verfuegbar <= 0:
        return

    kandidaten = []
    for r in range(9):
        for c in range(9):
            if (
                aktuelles_feld[r][c] == 0
                and eingaben[r][c].get().strip() != str(aktuelle_loesung[r][c])
            ):
                kandidaten.append((r, c))

    if not kandidaten:
        status_label.config(text="Bereits alle Zahlen richtig ausgefüllt!", fg="#86EFAC")
        return

    r, c = random.choice(kandidaten)
    korrekt = str(aktuelle_loesung[r][c])

    old_val = eingaben[r][c].get().strip()
    eingaben[r][c].delete(0, tk.END)
    eingaben[r][c].insert(0, korrekt)
    on_entry_change(r, c, old_val, korrekt)
    eingaben[r][c].config(bg=THEMES[theme_var.get()]["cell_correct"])

    tipps_verfuegbar -= 1
    tipp_button.config(text=f"💡 Tipp ({tipps_verfuegbar})")
    if tipps_verfuegbar == 0:
        tipp_button.config(state="disabled")

    status_label.config(text=f"Tipp eingetragen in Zeile {r + 1}, Spalte {c + 1}!", fg="#FDE047")
    zahl_hervorheben(korrekt, active_r=r, active_c=c)


def zuruecksetzen():
    for r in range(9):
        for c in range(9):
            if aktuelles_feld[r][c] == 0:
                e = eingaben[r][c]
                e.delete(0, tk.END)
                e.config(bg=get_cell_base_bg(r, c))
    undo_stack.clear()
    redo_stack.clear()
    restzaehler_aktualisieren()
    status_label.config(text="Spielfeld zurückgesetzt.", fg="#FDE047")


def loesung_anzeigen():
    global spiel_laeuft
    if not messagebox.askyesno("Lösung aufdecken", "Möchtest du wirklich die komplette Lösung sehen?"):
        return

    spiel_laeuft = False
    thm = THEMES[theme_var.get()]
    for r in range(9):
        for c in range(9):
            e = eingaben[r][c]
            if aktuelles_feld[r][c] == 0:
                e.delete(0, tk.END)
                e.insert(0, str(aktuelle_loesung[r][c]))
                e.config(bg=thm["cell_correct"])

    status_label.config(text="Lösung vollständig aufgedeckt.", fg="#CBD5E1")
    restzaehler_aktualisieren()


# ==============================================================================
# 10. SPEICHERN & LADEN (JSON SAVEGAME)
# ==============================================================================
def spiel_speichern():
    data = {
        "aktuelles_feld": aktuelles_feld,
        "aktuelle_loesung": aktuelle_loesung,
        "eingaben": [[eingaben[r][c].get().strip() for c in range(9)] for r in range(9)],
        "schwierigkeit": schwierigkeit.get(),
        "x_sudoku": x_sudoku_aktiv.get(),
        "modus": aktueller_modus,
        "vergangen": int(time.time() - startzeit) if startzeit else 0,
        "arcade_restzeit": arcade_restzeit,
        "tipps_verfuegbar": tipps_verfuegbar,
    }
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f)
        status_label.config(text="💾 Spielstand erfolgreich gespeichert!", fg="#4ADE80")
    except (OSError, json.JSONDecodeError, TypeError, KeyError) as ex:
        messagebox.showerror("Fehler", f"Konnte nicht speichern: {ex}")


def spiel_laden():
    global aktuelles_feld, aktuelle_loesung, startzeit, spiel_laeuft, tipps_verfuegbar
    global aktueller_modus, arcade_restzeit

    if not os.path.exists(SAVE_FILE):
        messagebox.showinfo("Laden", "Es wurde kein gespeicherter Spielstand gefunden.")
        return

    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        aktuelles_feld = data["aktuelles_feld"]
        aktuelle_loesung = data["aktuelle_loesung"]
        schwierigkeit.set(data["schwierigkeit"])
        x_sudoku_aktiv.set(data["x_sudoku"])
        aktueller_modus = data.get("modus", "Normal")
        tipps_verfuegbar = data.get("tipps_verfuegbar", 3)
        arcade_restzeit = data.get("arcade_restzeit", 90)

        startzeit = time.time() - data.get("vergangen", 0)
        spiel_laeuft = True
        undo_stack.clear()
        redo_stack.clear()

        thm = THEMES[theme_var.get()]
        for r in range(9):
            for c in range(9):
                e = eingaben[r][c]
                e.config(state="normal")
                e.delete(0, tk.END)
                gespeichert = data["eingaben"][r][c]

                if aktuelles_feld[r][c] != 0:
                    e.insert(0, str(aktuelles_feld[r][c]))
                    e.config(state="readonly", readonlybackground=get_cell_base_bg(r, c), fg=thm["cell_fixed_fg"])
                else:
                    if gespeichert:
                        e.insert(0, gespeichert)
                    e.config(bg=get_cell_base_bg(r, c), fg=thm["cell_user_fg"])

        tipp_button.config(text=f"💡 Tipp ({tipps_verfuegbar})")
        alle_hervorhebungen_zuruecksetzen()
        restzaehler_aktualisieren()
        status_label.config(text="📂 Spielstand erfolgreich geladen!", fg="#4ADE80")
    except (OSError, json.JSONDecodeError, TypeError, KeyError, tk.TclError) as ex:
        messagebox.showerror("Fehler", f"Konnte Spielstand nicht laden: {ex}")


# ==============================================================================
# 11. THEME WECHSELN
# ==============================================================================
def theme_wechseln(theme_name):
    thm = THEMES[theme_name]
    fenster.config(bg=thm["bg"])
    header_frame.config(bg=thm["bg"])
    top_row.config(bg=thm["bg"])
    info_frame.config(bg=thm["bg"])
    controls_frame.config(bg=thm["bg"])
    row1.config(bg=thm["bg"])
    row2.config(bg=thm["bg"])
    row3.config(bg=thm["bg"])
    row4.config(bg=thm["bg"])
    numpad_frame.config(bg=thm["bg"])

    titel_label.config(bg=thm["bg"], fg=thm["fg"])
    level_info_label.config(bg=thm["bg"], fg=thm["sub_fg"])
    zeit_label.config(bg=thm["bg"], fg="#FDE047")
    status_label.config(bg=thm["bg"], fg=thm["fg"])
    x_check.config(bg=thm["bg"], fg=thm["fg"], selectcolor=thm["card_bg"], activebackground=thm["bg"])

    theme_menu.config(bg=thm["card_bg"], fg=thm["btn_text"], activebackground=thm["btn_primary"], activeforeground=thm["btn_text"])
    theme_menu["menu"].config(bg=thm["card_bg"], fg=thm["btn_text"], activebackground=thm["btn_primary"], activeforeground=thm["btn_text"])
    level_menu.config(bg=thm["card_bg"], fg=thm["btn_text"], activebackground=thm["btn_primary"], activeforeground=thm["btn_text"])
    level_menu["menu"].config(bg=thm["card_bg"], fg=thm["btn_text"], activebackground=thm["btn_primary"], activeforeground=thm["btn_text"])

    neues_spiel_btn.config(bg=thm["btn_primary"])
    pruefen_btn.config(bg=thm["btn_success"])
    tipp_button.config(bg=thm["btn_warning"])
    arcade_btn.config(bg=thm["btn_arcade"])

    undo_btn.config(bg=thm["btn_secondary"])
    redo_btn.config(bg=thm["btn_secondary"])
    save_btn.config(bg=thm["btn_secondary"])
    load_btn.config(bg=thm["btn_secondary"])

    daily_btn.config(bg=thm["card_bg"])
    solver_btn.config(bg=thm["card_bg"])
    magic_solve_btn.config(bg=thm["btn_primary"])
    reset_btn.config(bg=thm["btn_secondary"])
    loesung_btn.config(bg=thm["btn_secondary"])

    for r in range(9):
        for c in range(9):
            if aktuelles_feld and aktuelles_feld[r][c] != 0:
                eingaben[r][c].config(readonlybackground=get_cell_base_bg(r, c), fg=thm["cell_fixed_fg"])
            else:
                eingaben[r][c].config(bg=get_cell_base_bg(r, c), fg=thm["cell_user_fg"])

    restzaehler_aktualisieren()


# ==============================================================================
# 12. ZEITMESSUNG (TIMER & COUNTDOWN)
# ==============================================================================
def zeit_aktualisieren():
    global timer_id, arcade_restzeit, spiel_laeuft

    if not fenster.winfo_exists():
        return

    if spiel_laeuft:
        if aktueller_modus == "Time Attack":
            arcade_restzeit -= 1
            zeit_label.config(text=f"⏱ {arcade_restzeit}s", fg="#F87171" if arcade_restzeit <= 20 else "#FDE047")
            if arcade_restzeit <= 0:
                spiel_laeuft = False
                status_label.config(text="💥 Zeit abgelaufen! Game Over!", fg="#F87171")
                messagebox.showwarning("Game Over", "Die Zeit ist abgelaufen! Versuche es noch einmal!")
        elif aktueller_modus == "Normal" and startzeit is not None:
            vergangen = int(time.time() - startzeit)
            zeit_label.config(text=f"⏱ {vergangen // 60:02d}:{vergangen % 60:02d}", fg="#FDE047")

    timer_id = fenster.after(1000, zeit_aktualisieren)


# ==============================================================================
# 13. KONTROLL-PANEL & BUTTONS
# ==============================================================================
controls_frame = tk.Frame(fenster)
controls_frame.pack(fill="x", padx=16, pady=(4, 6))

thm_init = THEMES[AKTIVES_THEME]

# Zeile 1: Hauptaktionen
row1 = tk.Frame(controls_frame)
row1.pack(fill="x", pady=2)

neues_spiel_btn = tk.Button(row1, text="🎲 Neu", font=("Arial", 9, "bold"), bg=thm_init["btn_primary"], fg="#FFF", command=lambda: neues_spiel())
neues_spiel_btn.pack(side="left", expand=True, fill="x", padx=1)

pruefen_btn = tk.Button(row1, text="✅ Prüfen", font=("Arial", 9, "bold"), bg=thm_init["btn_success"], fg="#FFF", command=pruefen)
pruefen_btn.pack(side="left", expand=True, fill="x", padx=1)

tipp_button = tk.Button(row1, text=f"💡 Tipp ({tipps_verfuegbar})", font=("Arial", 9, "bold"), bg=thm_init["btn_warning"], fg="#FFF", command=tipp_geben)
tipp_button.pack(side="left", expand=True, fill="x", padx=1)

arcade_btn = tk.Button(row1, text="⏱️ Time Attack", font=("Arial", 9, "bold"), bg=thm_init["btn_arcade"], fg="#FFF", command=time_attack_umschalten)
arcade_btn.pack(side="left", expand=True, fill="x", padx=1)


# Zeile 2: Undo, Redo, Speichern, Laden
row2 = tk.Frame(controls_frame)
row2.pack(fill="x", pady=2)

undo_btn = tk.Button(row2, text="↩ Undo", font=("Arial", 9), bg=thm_init["btn_secondary"], fg="#FFF", command=undo_zug)
undo_btn.pack(side="left", expand=True, fill="x", padx=1)

redo_btn = tk.Button(row2, text="↪ Redo", font=("Arial", 9), bg=thm_init["btn_secondary"], fg="#FFF", command=redo_zug)
redo_btn.pack(side="left", expand=True, fill="x", padx=1)

save_btn = tk.Button(row2, text="💾 Speichern", font=("Arial", 9), bg=thm_init["btn_secondary"], fg="#FFF", command=spiel_speichern)
save_btn.pack(side="left", expand=True, fill="x", padx=1)

load_btn = tk.Button(row2, text="📂 Laden", font=("Arial", 9), bg=thm_init["btn_secondary"], fg="#FFF", command=spiel_laden)
load_btn.pack(side="left", expand=True, fill="x", padx=1)


# Zeile 3: Spezial-Modi & Reset
row3 = tk.Frame(controls_frame)
row3.pack(fill="x", pady=2)

daily_btn = tk.Button(row3, text="📅 Tages-Rätsel", font=("Arial", 9), bg=thm_init["card_bg"], fg="#FFF", command=tages_raetsel)
daily_btn.pack(side="left", expand=True, fill="x", padx=1)

solver_btn = tk.Button(row3, text="📰 Zeitungs-Löser", font=("Arial", 9), bg=thm_init["card_bg"], fg="#FFF", command=custom_solver_modus)
solver_btn.pack(side="left", expand=True, fill="x", padx=1)

magic_solve_btn = tk.Button(row3, text="🪄 Magisch lösen", font=("Arial", 9, "bold"), bg=thm_init["btn_primary"], fg="#FFF", command=custom_sudoku_loesen)
magic_solve_btn.pack(side="left", expand=True, fill="x", padx=1)

reset_btn = tk.Button(row3, text="🔄 Reset", font=("Arial", 9), bg=thm_init["btn_secondary"], fg="#FFF", command=zuruecksetzen)
reset_btn.pack(side="left", expand=True, fill="x", padx=1)

loesung_btn = tk.Button(row3, text="👁️ Lösung", font=("Arial", 9), bg=thm_init["btn_secondary"], fg="#FFF", command=loesung_anzeigen)
loesung_btn.pack(side="left", expand=True, fill="x", padx=1)


# Zeile 4: Optionen (Schwierigkeit & X-Sudoku)
row4 = tk.Frame(controls_frame)
row4.pack(fill="x", pady=(4, 2))

tk.Label(row4, text="Level:", font=("Arial", 9, "bold")).pack(side="left", padx=(2, 4))
level_menu = tk.OptionMenu(
    row4,
    schwierigkeit,
    "Sehr Leicht", "Leicht", "Mittel", "Schwer", "Experte",
    command=lambda _: neues_spiel()
)
level_menu.config(font=("Arial", 9, "bold"), highlightthickness=0)
level_menu.pack(side="left", padx=2)

x_check = tk.Checkbutton(
    row4,
    text="✨ X-Sudoku",
    variable=x_sudoku_aktiv,
    command=lambda: neues_spiel(),
    font=("Arial", 9, "bold")
)
x_check.pack(side="right", padx=2)


# ==============================================================================
# 14. SPIELSTART
# ==============================================================================
theme_wechseln(AKTIVES_THEME)
neues_spiel()
zeit_aktualisieren()



def play_sudoku():
    neues_spiel()
    fenster.deiconify()
    fenster.lift()
    fenster.mainloop()

if __name__ == "__main__":
    fenster.mainloop()
