# Python Sudoku & Arcade Games Collection

Eine Sammlung aus 9×9-Sudoku (Tkinter) und weiteren Mini-Spielen (Pygame / Konsole), inklusive isomorphem Puzzle-Generator, X-Sudoku-Modus, Sound-/GIF-Feedback und automatischer Asset-Suche.

## 🚀 Installation & Start

### Voraussetzungen
- Python 3.8+ (inkl. Tkinter für Sudoku; unter Windows/macOS meist vorinstalliert)
- Pygame & Pillow (PIL) für Sound-Effekte, Grafikfenster und animierte GIFs:

```bash
pip install pygame pillow
```

### Repository klonen & starten

```bash
git clone [https://github.com/elias4864/Simple-Sudoku-Pygame.git](https://github.com/elias4864/Simple-Sudoku-Pygame.git)
cd Simple-Sudoku-Pygame/src
python main.py
```

## 🎮 Spiele im Überblick

### 1. Python Sudoku – Master Edition (Tkinter)
9×9-Sudoku mit 5 Schwierigkeitsstufen, X-Sudoku-Modus, Tastatursteuerung, Tipp-System und Live-Timer.

- **Regeln:** Jede Zeile, jede Spalte und jeder 3×3-Block enthält die Zahlen 1–9 ohne Duplikate. Bei aktivem X-Sudoku gilt das zusätzlich für beide Hauptdiagonalen (lila markiert).
- **Steuerung:** `1–9` (Zahl eintragen), `Backspace` / `Entf` (Feld leeren), `↑` `↓` `←` `→` (Feld wechseln), Linksklick (Feld wählen & gleiche Zahlen hervorheben).
- **Funktionen:** 5 Stufen (Sehr Leicht ~44 bis Experte ~24 Vorgaben), Tipp-System (max. 3/Runde), Echtzeit-Check, Reset & Lösungsanzeige.

### 2. Blackjack (Pygame / Konsole)
Konsolenbasiertes Blackjack mit mehreren Schwierigkeitsstufen, Schuh, Sound-Effekten und Pygame-Ergebnisfenstern.

- **Ablauf:** Stufe (1–3) wählen → Einsatz setzen (`q` zum Beenden) → Zug wählen (`h` Hit, `s` Stand, `d` Double bei 2 Karten & Guthaben).
- **Auswertung:** Dealer zieht bis mindestens 17 (ggf. Soft 17); Sieg, Niederlage oder Push erscheinen mit Audio und Bild/GIF.
- **Code-Hinweise:** `"Pong"` in `CARDS_LIST` ggf. entfernen; Medien werden über `_find_asset()` gesucht.

### 3. Mathe-Quiz / Rechenspiel (Pygame / Konsole)
Rundenbasiertes Kopfrechnen (Standard: `RUNDEN = 10`, `ZEITLIMIT_SEK = 30`) mit `+`, `-`, `*`, `//`, `%` und `**` sowie Pygame-Feedback.

- **Hinweis:** Für animierte GIFs wird Pillow (PIL) benötigt; sonst Fallback auf statische Bilder oder Konsole.

### 4. Jump and Run (Pygame)
2D-Plattformer (900×500) mit Münzen, Ziel-Flagge, Sounds, Bildern/GIFs und steigender Gefahr durch Lava.

- **Steuerung:** `←`/`→` oder `A`/`D` (laufen), `Leertaste`/`↑`/`W` (springen), `R` (Neustart), `ESC` (Beenden).
- **Spielmechanik:** Nach 30 Sekunden (`lava_delay_seconds = 30.0`) steigt die Lava an; Münzen einsammeln und das Ziel erreichen, bevor Lava oder Absturz dich erwischen.

### 5. Pong / Geek-Match (Pygame)
Schläger-Duell (900×600, 30 FPS) mit Zielpunktzahl (`TARGET_SCORE = 5`), 30-Sekunden-Matchlimit (`MATCH_TIME_LIMIT_MS = 30_000`), Buffs (`speed`, `big`, Feuer-Boost), Ball-Trail, Uhrzeit-/Daueranzeige und Sound-/GIF-Feedback.

- **Hinweise:** Medien (`Win.jpg`, `Lost.jpg`, `Draw.gif`, `Welcome.gif`, `Thanking.gif`, `background.jpg`, `clock_click.mp3` und MP3-Sounds) werden über `_find_asset()` geladen; bei fehlenden Audiodateien greifen Beep- bzw. Klick-Fallbacks.

## 📐 Projektstruktur

```text
Sudoku/
├── src/
│   ├── main.py                  # Haupteinstiegspunkt (Menü & Spielauswahl)
│   ├── art_pictures_and_more/
│   ├── black_jack/
│   ├── guess_the_number/
│   ├── hangman/
│   ├── jump_and_run/
│   ├── math/
│   ├── Maze/
│   ├── pong/
│   ├── quiz/
│   ├── rock_paper_sissirs/
│   ├── snake/
│   ├── spezial_jahreszeiten/
│   ├── sudoku/
│   ├── terraform/
│   ├── tic_tac_toe/
│   ├── turm_based_games/
│   └── abschluss.mp4
├── Tests/
│   └── Test1pygame.py           # Pygame-Prototyp / Tests
├── README.md
└── LICENSE
```

## 🗺️ Roadmap & Meilensteine

- [x] Klare 3×3-Block-Darstellung
- [x] 5 kalibrierte Schwierigkeitsstufen
- [x] Isomorpher Puzzle-Generator
- [x] X-Sudoku-Modus (Diagonalen)
- [x] Zahlen-Hervorhebung & Pfeiltasten-Navigation
- [x] Tipp-System & Echtzeit-Prüfung
- [x] Formatierter MM:SS-Live-Timer
- [ ] Bleistiftnotizen / Kandidaten-Modus
- [ ] Pygame-Version mit Soundeffekten & Animationen
- [ ] Lokale Bestzeiten / Highscores (`scores.json`)

## 👥 Autoren

- Elias Kaiser ([@elias4864](https://github.com/elias4864))
- Vincent Diergardt

## 📄 Lizenz

Dieses Projekt steht unter der **Apache 2.0 License** – siehe `LICENSE`.
