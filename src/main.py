from importlib.util import module_from_spec, spec_from_file_location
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
from tic_tac_toe.tictactoe_board import draw_grid
from pong.ponggame import play_pong
from quiz.quiz import game as play_quiz
from rock_paper_sissirs.rockpapersissors import rock_paper_scissors
from snake.snakegame import run_game
from sudoku.sudoku_easy import draw
from spezial_jahreszeiten.weihnachtskalender import play_kalendar
from jump_and_run.jumpandrun import jumpandrun
from guess_the_number.guessnumber import guess_the_number
from sudoku.sudoku import play_sudoku
from tic_tac_toe.tictactoe import play_tictactoe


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


def _load_zahlenraten():
    zr_path = Path(SRC_DIR) / "math" / "zahlenraten.py"
    if not zr_path.exists():
        print(f"Hinweis: {zr_path} wurde nicht gefunden.")
        return lambda: print("Zahlenraten ist aktuell nicht verfügbar.")

    spec = spec_from_file_location("custom_zahlenraten_game", zr_path)
    if spec is None or spec.loader is None:
        return lambda: print("Zahlenraten konnte nicht geladen werden.")

    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)

    fn = getattr(mod, "zahlenraten", None)
    if callable(fn):
        return fn

    return lambda: print("In zahlenraten.py fehlt die Funktion zahlenraten().")


THANKS_IMAGE_PATH = _find_asset(
    "Thanking.gif",
    ("*thanking*.gif", "*thanking*.jpg", "*thanking*.png"),
)


def _load_gif_frames(
    image_path: Path, width: int, height: int
) -> list[tuple[pygame.Surface, int]] | None:
    try:
        from PIL import Image, ImageSequence
    except ImportError:
        return None

    frames: list[tuple[pygame.Surface, int]] = []
    with Image.open(image_path) as pil_img:
        for frame in ImageSequence.Iterator(pil_img):
            duration = max(20, int(frame.info.get("duration", 80)))
            rgba_frame = frame.convert("RGBA")
            surface = pygame.image.frombuffer(
                rgba_frame.tobytes(), rgba_frame.size, "RGBA"
            ).copy()
            scaled = pygame.transform.smoothscale(surface, (width, height))
            frames.append((scaled, duration))
    return frames if frames else None


def show_thanks_animation(max_duration_ms: int = 3500):
    if THANKS_IMAGE_PATH is None or not Path(THANKS_IMAGE_PATH).exists():
        return

    frames = _load_gif_frames(Path(THANKS_IMAGE_PATH), 640, 480)
    if not frames:
        _show_result_image(Path(THANKS_IMAGE_PATH), "Thanks for playing!")
        return

    _reset_pygame()
    pygame.init()
    screen = pygame.display.set_mode((640, 480))
    pygame.display.set_caption("Thanks for playing!")
    clock = pygame.time.Clock()

    start_ticks = pygame.time.get_ticks()
    frame_index = 0
    last_switch = start_ticks
    running = True

    while running:
        now = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                running = False

        if now - start_ticks >= max_duration_ms:
            running = False

        _, current_duration = frames[frame_index]
        if now - last_switch >= current_duration:
            frame_index = (frame_index + 1) % len(frames)
            last_switch = now

        screen.fill((25, 25, 35))
        screen.blit(frames[frame_index][0], (0, 0))
        pygame.display.flip()
        clock.tick(60)

    _reset_pygame()


def show_start_screen():
    print(Logo)
    if ascii_art_2:
        print(ascii_art_2)
    print(start_bild)


def main():
    show_start_screen()

    playgame = True
    while playgame:
        choice_one = (
            input(
                'What do you want to play? "C: Color games", '
                '"B: Black White games" or "Q: Quit": '
            )
            .strip()
            .lower()
        )

        if choice_one == "c":
            color_choice = (
                input(
                    f'Which Color game will you play? {games["Color Games"]} (or "Z" to go back): '
                )
                .strip()
                .lower()
            )
            if color_choice == "z":
                continue
            elif color_choice == "1":
                _run_game("Maze Runner", play_mazerunner)
            elif color_choice == "2":
                _run_game("Guess the Number", guess_the_number)
            elif color_choice == "3":
                _run_game("Pong", play_pong)
            elif color_choice == "4":
                _run_game("Quiz", play_quiz)
            elif color_choice == "5":
                _run_game("Snake", run_game)
            elif color_choice == "6":
                _run_game("Sudoku", play_sudoku)
            elif color_choice == "7":
                _run_game("Jump and Run", jumpandrun)

            elif color_choice == "8":
                _run_game("Sudoku Board",draw)
            else:
                print("Invalid selection.")

        elif choice_one == "b":
            old_choice = (
                input(
                    f'Which Black White Game will you play? {games["Black White Games"]} (or "Z" to go back): '
                )
                .strip()
                .lower()
            )
            if old_choice == "z":
                continue
            elif old_choice == "1":
                print("\n" * 10)
                _run_game("Blackjack", play_blackjack)
            elif old_choice == "2":
                print("\n" * 10)
                _run_game("Rock Paper Scissors", rock_paper_scissors)
            elif old_choice == "3":
                print("\n" * 10)
                _run_game("Weihnachtskalender", play_kalendar)
            elif old_choice == "4":
                print("\n" * 10)
                _run_game("Tic Tac Toe", play_tictactoe)
            elif old_choice == "5":
                print("\n" * 10)
                play_zahlenraten = _load_zahlenraten()
                letzte_punkte = _run_game("Zahlenraten", play_zahlenraten)
                print(f"Zuletzt erreichte Punkte im Mathe-Rätsel: {letzte_punkte}\n")
            elif old_choice == "6":
                print("\n" * 10)
                _run_game("Tic Tac Toe Board", draw_grid)
            else:
                print("Invalid selection.")

        elif choice_one == "q":
            print("Thanks for playing!")
            show_thanks_animation()
            playgame = False

        else:
            print(
                'Please enter "C" for Color Games, "B" for Black White Games or "Q" to Quit.'
            )


if __name__ == "__main__":
    main()