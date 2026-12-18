Python Sudoku & Arcade Collection

Eine Sammlung aus 9×9-Sudoku (Tkinter) und weiteren Mini-Spielen (Pygame / Konsole), inklusive isomorphem Puzzle-Generator, X-Sudoku-Modus, Sound-/GIF-Feedback und automatischer Asset-Suche.🚀 Installation & StartVoraussetzungenPython 3.8+ (inkl. Tkinter für Sudoku; unter Windows/macOS meist vorinstalliert)Pygame & Pillow (PIL) (für Sound-Effekte, Grafikfenster und animierte GIFs):Bashpip install pygame pillow
Repository klonen & startenBashgit clone https://github.com/elias4864/Simple-Sudoku-Pygame.git
cd Simple-Sudoku-Pygame/src
python main.py
🎮 Spiele im Überblick
1. Python Sudoku – Master Edition (Tkinter)9×9-Sudoku mit 5 Schwierigkeitsstufen, X-Sudoku-Modus, Tastatursteuerung, Tipp-System und Live-Timer.Regeln: Jede Zeile, jede Spalte und jeder 3×3-Block enthält die Zahlen 1–9 ohne Duplikate. Bei aktivem X-Sudoku gilt das zusätzlich für beide Hauptdiagonalen (lila markiert).Steuerung:1–9: Zahl eintragenBackspace / Entf: Feld leeren↑ ↓ ← →: Feld wechselnLinksklick: Feld wählen & gleiche Zahlen hervorhebenFunktionen: 5 Stufen (Sehr Leicht ~44 bis Experte ~24 Vorgaben), Tipp-System (max. 3/Runde), Echtzeit-Check, Reset & Lösungsanzeige.2. Blackjack (Pygame / Konsole)Konsolenbasiertes Blackjack mit mehreren Schwierigkeitsstufen, Schuh, Sound-Effekten und Pygame-Ergebnisfenstern.Ablauf: Stufe (1–3) wählen → Einsatz setzen (q zum Beenden) → Zug wählen (h Hit, s Stand, d Double bei 2 Karten & Guthaben).Auswertung: Dealer zieht bis mindestens 17 (ggf. Soft 17); Sieg, Niederlage oder Push erscheinen mit Audio und Bild/GIF.Code-Hinweise: "Pong" in CARDS_LIST ggf. entfernen; Medien werden über _find_asset() gesucht.3. Mathe-Quiz / Rechenspiel (Pygame / Konsole)Rundenbasiertes Kopfrechnen (Standard: RUNDEN = 10, ZEITLIMIT_SEK = 30) mit +, -, *, //, % und ** sowie Pygame-Feedback.Hinweis: Für animierte GIFs wird Pillow (PIL) benötigt; sonst Fallback auf statische Bilder oder Konsole.4. Jump and Run (Pygame)2D-Plattformer (900×500) mit Münzen, Ziel-Flagge, Sounds, Bildern/GIFs und steigender Gefahr durch Lava.Steuerung: ←/→ oder A/D (laufen), Leertaste/↑/W (springen), R (Neustart), ESC (Beenden).Spielmechanik: Nach 30 Sekunden (lava_delay_seconds = 30.0) steigt die Lava an; Münzen einsammeln und das Ziel erreichen, bevor Lava oder Absturz dich erwischen.5. Pong / Geek-Match (Pygame)Schläger-Duell (900×600, 30 FPS) mit Zielpunktzahl (TARGET_SCORE = 5), 30-Sekunden-Matchlimit (MATCH_TIME_LIMIT_MS = 30_000), Buffs (speed, big, Feuer-Boost), Ball-Trail, Uhrzeit-/Daueranzeige und Sound-/GIF-Feedback.Hinweise: Medien (Win.jpg, Lost.jpg, Draw.gif, Welcome.gif, Thanking.gif, background.jpg, clock_click.mp3 und MP3-Sounds) werden über _find_asset() geladen; bei fehlenden Audiodateien greifen Beep- bzw. Klick-Fallbacks.🕹️ Arcade Games ÜbersichtBlack White GamesNr.SpielKurzbeschreibung & Hinweissrc/-Ordner1Black JackKarten-Duell mit Stufen (1–3), Einsatz, Hit/Stand/Double sowie Sound- & Bild-Feedback.black_jack/2Rock, Paper and ScissorsKlassisches Schere, Stein, Papier gegen Computer oder im Duell.rock_paper_sissirs/3Advent calendarTägliche Überraschungen/Rätsel im Dezember (saisonale Module).spezial_jahreszeiten/4Tic Tac Toe3×3-Runde abwechselnd mit X und O bis Drei-in-einer-Reihe oder Remis.tic_tac_toe/5MatheaufgabenKopfrechnen mit steigender Schwierigkeit, Operatoren (+, -, *, //, %, **) und Zeitlimit.math/6Tic Tac Toe BoardBrett-/GUI- bzw. Anzeigevariante für Tic Tac Toe.tic_tac_toe/Color GamesNr.SpielKurzbeschreibung & Hinweissrc/-Ordner1Maze Hunter (2 Players)Labyrinth-Jagd für 2 Spieler mit Ziel-/Suchmechanik.Maze/2Guess the NumberZahlenraten mit Hinweisen (zu hoch / zu niedrig) und Versuchen.guess_the_number/3Pong (2 Players)Schläger-Duell mit Zielpunktzahl, Zeitlimit, Buffs, Trail und Audio-Feedback.pong/4QuizMultiple-Choice- oder Wissensfragen-Runde.quiz/5SnakeSchlange steuern, Futter sammeln, Kollisionen mit Rand und Körper vermeiden.snake/6Sudoku9×9-Rätsel (inkl. Stufen, X-Sudoku, Tastatursteuerung, Tipps und Timer).sudoku/7Jump and Run2D-Plattformer mit Münzen, Ziel-Flagge und steigender Lava nach 30 Sekunden.jump_and_run/8Sudoku BoardBrett-/Ansichts- bzw. Editor-Modus für Sudoku.sudoku/📐 ProjektstrukturSudoku/
├── src/
│   ├── main.py              # Haupteinstiegspunkt (Menü & Spielauswahl)
│   ├── black_jack/
│   ├── guess_the_number/
│   ├── jump_and_run/
│   ├── math/
│   ├── Maze/
│   ├── pong/
│   ├── quiz
│   ├── rock_paper_sissirs/
│   ├── snake/
│   ├── spezial_jahreszeiten/
│   ├── sudoku/
│   ├── tic_tac_toe/
│   └── turm_based_games/
├── Tests/
│   └── Test1pygame.py       # Pygame-Prototyp / Tests
├── README.md
└── LICENSE


# Apache 2.0 License
🗺️ Roadmap & Meilensteine[x] Klare 3×3-Block-Darstellung[x] 5 kalibrierte Schwierigkeitsstufen[x] Isomorpher Puzzle-Generator[x] X-Sudoku-Modus (Diagonalen)[x] Zahlen-Hervorhebung & Pfeiltasten-Navigation[x] Tipp-System & Echtzeit-Prüfung[x] Formatierter MM:SS-Live-Timer[ ] Bleistiftnotizen / Kandidaten-Modus[ ] Pygame-Version mit Soundeffekten & Animationen[ ] Lokale Bestzeiten / Highscores (scores.json)👥 AutorenElias Kaiser (@elias4864)Vincent Diergardt📄 LizenzDieses Projekt steht unter der Apache 2.0 License – siehe LICENSE.
