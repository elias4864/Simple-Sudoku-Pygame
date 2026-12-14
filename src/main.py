import importlib.util
from pathlib import Path
import sys

import pygame

SRC_DIR = str(Path(__file__).resolve().parent)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from Maze.maze import play_mazerunner
from black_jack.blackjack import play_blackjack, _find_asset, _show_result_image
from art_pictures_and_more.art import Logo, start_bild, ascii_art_2
from art_pictures_and_more.game_dixionary import games
from pong.ponggame import play_pong
from quiz.quiz import game
from rock_paper_sissirs.rockpapersissors import rock_paper_scissors
from snake.snakegame import play_snake
from spezial_jahreszeiten.weihnachtskalender import play_kalendar
from sudoku.sudoku import play_sudoku
from tic_tac_toe.tictactoe import play_tictactoe
from guess_the_number.guessnumber import game


def _load_guess_the_number():
    gtn_path = Path(SRC_DIR) / "guess_the_number" / "guessnumber.py"
    if not gtn_path.exists():
        print(f"Hinweis: {gtn_path} wurde nicht gefunden.")
        return lambda: print("Guess the Number ist aktuell nicht verfügbar.")

    spec = importlib.util.spec_from_file_location("guess_the_number_game", gtn_path)
    if spec is None or spec.loader is None:
        return lambda: print("Guess the Number konnte nicht geladen werden.")

    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    for func_name in ("play_guess_the_number", "guess_the_number", "play_game", "play", "game", "main"):
        fn = getattr(mod, func_name, None)
        if callable(fn):
            return fn

    available = [name for name in dir(mod) if not name.startswith("_")]
    print(f"Hinweis: Keine passende Startfunktion in guessnumber.py gefunden. Vorhanden: {available}")
    return lambda: print("In guessnumber.py fehlt eine aufrufbare Spielfunktion (z. B. play_guess_the_number()).")


play_guess_the_number = _load_guess_the_number()


THANKS_IMAGE_PATH = _find_asset(
    "Thanks.gif",
    ("*thanks*.gif", "*thanks*.jpg", "*thanks*.png"),
)


def _load_gif_frames(image_path: Path, width: int, height: int) -> list[tuple[pygame.Surface, int]] | None:
    try:
        from PIL import Image, ImageSequence
    except ImportError:
        return None

    frames: list[tuple[pygame.Surface, int]] = []
    with Image.open(image_path) as pil_img:
        for frame in ImageSequence.Iterator(pil_img):
            duration = int(frame.info.get("duration", 80))
            duration = max(20, duration)
            rgba_frame = frame.convert("RGBA")
            surface = pygame.image.frombuffer(
                rgba_frame.tobytes(), rgba_frame.size, "RGBA"
            ).copy()
            scaled = pygame.transform.smoothscale(surface, (width, height))
            frames.append((scaled, duration))
    return frames if frames else None


def show_start_screen():
    print(Logo)
    if ascii_art_2:
        print(ascii_art_2)
    print(start_bild)


def main():
    show_start_screen()

    playgame = True
    while playgame:
        choice_one = input(
            'What do you want to play? "C: Color games", "B: Black White games" or "Q: Quit": '
        ).strip().lower()

        if choice_one == "c":
            color_choice = input(
                f'Which Color game will you play? {games["Color Games"]}: '
            ).strip()
            if color_choice == "1":
                play_mazerunner()
            elif color_choice == "2":
                game()
            elif color_choice == "3":
                play_pong()
            elif color_choice == "4":
                game()
            elif color_choice == "5":
                play_snake()
            elif color_choice == "6":
                play_sudoku()
            else:
                print("Invalid selection.")

        elif choice_one == "b":
            old_choice = input(
                f'Which Black White Game will you play? {games["Black White Games"]}: '
            ).strip()

            if old_choice == "1":
                print("\n" * 100)
                play_blackjack()
            elif old_choice == "2":
                print("\n" * 100)
                rock_paper_scissors()
            elif old_choice == "3":
                print("\n" * 100)
                play_kalendar()
            elif old_choice == "4":
                print("\n" * 100)
                play_tictactoe()
            else:
                print("Invalid selection.")

        elif choice_one == "q":
            print("Thanks for playing!")
            _show_result_image(THANKS_IMAGE_PATH, "Thanks for playing!", duration_ms=2500)

            playgame = False
        else:
            print('Please enter "C" for Color Games, "B" for Black White Games or "Q" to Quit.')


if __name__ == "__main__":
    main()