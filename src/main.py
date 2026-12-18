from pathlib import Path
import sys

import pygame

SRC_DIR = str(Path(__file__).resolve().parent)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from Maze.maze import play_mazerunner
from art_pictures_and_more.art import Logo
from sudoku.sudoku_easy import play_sudoku_board
from tic_tac_toe.tic_tac_toe_pygame import play_tic_tac_toe_pygame


def _reset_pygame() -> None:
    """Setzt Pygame-Display und Mixer sauber zurück, damit das nächste Spiel problemlos startet."""
    try:
        if pygame.mixer.get_init():
            pygame.mixer.quit()
    except Exception:
        pass
    try:
        if pygame.get_init():
            pygame.quit()
    except Exception:
        pass


def _run_game(name: str, func) -> object:
    """Führt ein gewähltes Spiel aus und fängt Fehler oder vorzeitiges Beenden ab."""
    _reset_pygame()
    try:
        return func()
    except SystemExit:
        print(f"\n[{name}] wurde beendet – zurück zum Hauptmenü.")
        return None
    except Exception as exc:
        print(f"\n[{name}] Fehler beim Ausführen: {exc}")
        return None
    finally:
        _reset_pygame()


def _play_adventskalender() -> None:
    from spezial_jahreszeiten.weihnachtskalender import play_kalendar

    play_kalendar()


def _play_rock_paper_scissors() -> None:
    from rock_paper_sissirs.rockpapersissors import rock_paper_scissors

    rock_paper_scissors()


def _play_guess_the_number() -> None:
    from guess_the_number.guessnumber import play_guess_the_number

    play_guess_the_number()


def show_start_screen():
    print(Logo)


def _choose_from_list(title: str, items: list[tuple[str, object]]) -> object:
    """Zeigt ein nummeriertes Untermenü an und gibt die gewählte Funktion oder 'BACK' zurück."""
    while True:
        print(f"\n--- {title} ---")
        for idx, (label, _) in enumerate(items, start=1):
            print(f"[{idx}] {label}")
        print("[Z] Back to main menu")

        choice = input(f"Select a game (1-{len(items)} or Z): ").strip().lower()
        if choice == "z":
            return "BACK"
        if choice.isdigit():
            num = int(choice)
            if 1 <= num <= len(items):
                return items[num - 1][1]
        print(f"Invalid selection. Please enter a number from 1 to {len(items)} or 'Z' to go back.")


GAMES = {
    "Black White Games": [
        "1. Adventskalender",
        "2. Schere, Stein, Papier",
    ],
    "Color Games": [
        "1. Maze Hunter (2 Players)",
        "2. Sudoku Board",
        "3. Tic Tac Toe Pygame",
        "4. Guess the Number",
    ],
}


def main():
    show_start_screen()

    color_games = [
        ("Maze Hunter (2 Players)", lambda: _run_game("Maze Runner", play_mazerunner)),
        ("Sudoku Board", lambda: _run_game("Sudoku Board", play_sudoku_board)),
        ("Tic Tac Toe Pygame", lambda: _run_game("Tic Tac Toe Pygame", play_tic_tac_toe_pygame)),
        (
            "Guess the Number",
            lambda: _run_game("Guess the Number", _play_guess_the_number),
        ),
    ]

    bw_games = [
        ("Adventskalender", lambda: _run_game("Adventskalender", _play_adventskalender)),
        (
            "Schere, Stein, Papier",
            lambda: _run_game("Schere, Stein, Papier", _play_rock_paper_scissors),
        ),
    ]

    playgame = True
    while playgame:
        print("\n=== MAIN MENU ===")
        print("[C] Color Games")
        print("[B] Black & White Games")
        print("[Q] Quit")

        choice_one = input("Your choice (C / B / Q): ").strip().lower()

        if choice_one == "c":
            action = _choose_from_list("Color Games", color_games)
            if callable(action):
                action()

        elif choice_one == "b":
            print("\n" * 100)
            action = _choose_from_list("Black & White Games", bw_games)
            if callable(action):
                action()

        elif choice_one == "q":
            print("Thanks for playing Code Arcade!")
            print("© 2026 made by OneShot Version 1.0.0")

            playgame = False

        else:
            print('Please enter "C" for Color Games, "B" for Black & White Games or "Q" to Quit.')


if __name__ == "__main__":
    main()