# 🧩 Python Sudoku – Master Edition

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![GUI](https://img.shields.io/badge/GUI-Tkinter-green.svg)](https://docs.python.org/3/library/tkinter.html)

A modern, feature-rich 9x9 Sudoku game built in Python with Tkinter. Includes 5 calibrated difficulty levels, an infinite isomorphic puzzle generator, an optional X-Sudoku (diagonals) mode, smart number highlighting, smooth keyboard navigation, and built-in hints!

---

## ✨ Features

- **🔲 Distinct 3x3 Grid Layout**: Clear visual separation of 3x3 sub-grids with styled borders and color coding for optimal readability.
- **⚡ 5 Calibrated Difficulty Levels**:
  - **Sehr Leicht (Very Easy)**: ~44 clues – relaxed & beginner-friendly.
  - **Leicht (Easy)**: ~36 clues.
  - **Mittel (Medium)**: ~30 clues.
  - **Schwer (Hard)**: ~26 clues – mathematically guaranteed unique solution.
  - **Experte (Expert)**: ~24 clues – challenging deductive puzzles.
- **🎲 Infinite Puzzle Generation**: Mathematically sound isomorphic permutations (random digit mapping, row/column block swaps, and transpositions) generate fresh, uniquely solvable boards instantly on every new game.
- **✨ X-Sudoku Mode (Diagonal Sudoku)**: Optional game mode where both main diagonals (highlighted in soft purple) must also contain the numbers 1–9 without duplicates.
- **💡 Smart Number Highlighting**: Selecting or typing any number automatically highlights all matching numbers across the entire board.
- **⌨️ Smooth Keyboard Navigation**: Navigate effortlessly between cells using the arrow keys (`↑`, `↓`, `←`, `→`).
- **🛡️ Input Validation**: Auto-filters non-digits and limits each cell to single-digit values (1–9).
- **💡 Hint System (Tipp)**: Reveals a random empty or incorrect cell with the correct solution (up to 3 hints per round).
- **✅ Real-time Solution Checking**: Highlights correct numbers in soft green and errors in soft red.
- **⏱️ Live Game Timer**: Formatted `MM:SS` timer that automatically stops when the puzzle is solved.
- **🔄 Reset & Solution Reveal**: Clear your inputs back to the start state, or reveal the complete solution.

---

## 🎮 How to Play & Controls

### Rules
1. Fill each empty cell in the 9x9 grid with a digit from **1 to 9**.
2. Each row, column, and 3x3 block must contain the digits 1–9 without repetition.
3. If **X-Sudoku** is enabled, both main diagonals (highlighted in lavender) must also contain digits 1–9 with no repetition.

### Controls
| Key / Action | Function |
| :--- | :--- |
| `1` – `9` | Enter number into the active cell |
| `Backspace` / `Delete` | Clear active cell |
| `↑` `↓` `←` `→` (Arrow keys) | Move between cells |
| Left Click | Select cell & highlight all matching numbers on the board |

---

## 🚀 Installation & Getting Started

### Prerequisites
- **Python 3.8** or higher installed on your system.
- **Tkinter** (included by default in standard Python installations on Windows and macOS).

### Run the Game
1. Clone this repository:
   ```bash
   git clone https://github.com/elias4864/Simple-Sudoku-Pygame.git
   cd Simple-Sudoku-Pygame
   ```
2. Start the game:
   ```bash
   python main.py
   ```

---

## 📐 Project Structure

```
Sudoku/
├── main.py              # Main game application (GUI, generator, gameplay logic)
├── Tests/
│   └── Test1pygame.py   # Pygame prototype / experimental tests
├── README.md            # Project documentation
└── LICENSE              # Apache 2.0 License
```

---

## 🗺️ Roadmap & Completed Milestones

- [x] Clear 3x3 block visual styling
- [x] 5 calibrated difficulty levels
- [x] Instant isomorphic puzzle generator
- [x] X-Sudoku (Diagonal Sudoku) mode
- [x] Number highlighting & Arrow key navigation
- [x] Hint system & real-time checking
- [x] Formatted MM:SS live timer
- [ ] Pencil marks / Notes mode (candidates in cells)
- [ ] Pygame version with sound effects and animations
- [ ] Local high score / Best time tracking (`scores.json`)

---

## 👥 Authors

Developed with ❤️ by:
- **Elias Kaiser** ([@elias4864](https://github.com/elias4864))
- **Vincent Diergardt**

---

## 📄 License
This project is licensed under the Apache 2.0 License - see the [LICENSE](LICENSE) file for details.
