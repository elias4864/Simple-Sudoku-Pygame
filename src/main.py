import sys
import traceback
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pygame

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))


def _reset_pygame() -> None:
    """Setzt Pygame-Display, Mixer und Hauptmodul sauber zurück."""
    try:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
            pygame.mixer.stop()
            pygame.mixer.quit()
    except Exception:  # noqa: S110, BLE001 - cleanup is best-effort during shutdown
        pass

    try:
        if pygame.display.get_init():
            pygame.display.quit()
    except Exception:  # noqa: S110, BLE001 - cleanup is best-effort during shutdown
        pass

    try:
        if pygame.get_init():
            pygame.quit()
    except Exception:  # noqa: S110, BLE001 - cleanup is best-effort during shutdown
        pass


def _load_attr(module_path: str, attr_name: str):
    """Importiert ein Modul dynamisch und holt das gewünschte Attribut/Funktion."""
    mod = __import__(module_path, fromlist=[attr_name])
    return getattr(mod, attr_name)


def _run_game(name: str, func) -> object:
    """Führt ein gewähltes Spiel mit sauberem Pygame-Reset davor und danach aus."""
    _reset_pygame()
    try:
        return func()
    except SystemExit:
        print(f"\n[{name}] wurde beendet – zurück zum Hauptmenü.")
        return None
    except Exception as exc:  # noqa: BLE001 - game isolation keeps the menu running
        print(f"\n[{name}] Fehler beim Ausführen: {exc}")
        traceback.print_exc()
        return None
    finally:
        _reset_pygame()


def _load_zahlenraten():
    zr_path = SRC_DIR / "math" / "zahlenraten.py"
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


def _play_zahlenraten_with_score() -> None:
    play_zahlenraten = _load_zahlenraten()
    letzte_punkte = _run_game("Zahlenraten", play_zahlenraten)
    print(f"Zuletzt erreichte Punkte im Mathe-Rätsel: {letzte_punkte}\n")


def _get_thanks_image_path() -> Path | None:
    try:
        find_asset = _load_attr("black_jack.blackjack", "_find_asset")
        path = find_asset(
            "Thanking.gif",
            ("*thanking*.gif", "*thanking*.jpg", "*thanking*.png"),
        )
        return Path(path) if path and Path(path).exists() else None
    except Exception:  # noqa: BLE001 - missing assets use a non-animated fallback
        return None


def _load_gif_frames(
    image_path: Path, width: int, height: int
) -> list[tuple[pygame.Surface, int]] | None:
    try:
        from PIL import Image, ImageSequence
    except ImportError:
        return None

    frames: list[tuple[pygame.Surface, int]] = []
    try:
        with Image.open(image_path) as pil_img:
            for frame in ImageSequence.Iterator(pil_img):
                duration = max(20, int(frame.info.get("duration", 80)))
                rgba_frame = frame.convert("RGBA")
                surface = pygame.image.frombuffer(
                    rgba_frame.tobytes(), rgba_frame.size, "RGBA"
                ).copy()
                scaled = pygame.transform.smoothscale(surface, (width, height))
                frames.append((scaled, duration))
    except Exception:  # noqa: BLE001 - Pillow and Pygame decoding failures use a fallback
        return None

    return frames if frames else None


def show_thanks_animation(max_duration_ms: int = 3500) -> None:
    thanks_path = _get_thanks_image_path()
    if thanks_path is None:
        return

    _reset_pygame()
    frames = _load_gif_frames(thanks_path, 640, 480)

    if not frames:
        try:
            show_result_img = _load_attr("black_jack.blackjack", "_show_result_image")
            pygame.init()
            show_result_img(thanks_path, "Thanks for playing!")
        except Exception:  # noqa: S110, BLE001 - optional thanks animation must not block the menu
            pass
        finally:
            _reset_pygame()
        return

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


def show_start_screen() -> None:
    try:
        art_mod = __import__(
            "art_pictures_and_more.art", fromlist=["Logo", "start_bild", "ascii_art_2"]
        )
        print(getattr(art_mod, "Logo", ""))
        ascii_art_2 = getattr(art_mod, "ascii_art_2", "")
        if ascii_art_2:
            print(ascii_art_2)
        start_bild = getattr(art_mod, "start_bild", "")
        if start_bild:
            print(start_bild)
    except Exception:  # noqa: BLE001 - ASCII/asset startup output is optional
        print("=== ARCADE GAMES ===")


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
        print(
            f"Invalid selection. Please enter a number from 1 to {len(items)} or 'Z' to go back."
        )


def main() -> None:
    _reset_pygame()
    show_start_screen()

    color_games = [
        (
            "Maze Hunter (2 Players)",
            lambda: _run_game(
                "Maze Runner", lambda: _load_attr("Maze.maze", "play_mazerunner")()
            ),
        ),
        (
            "Guess the Number",
            lambda: _run_game(
                "Guess the Number",
                lambda: _load_attr("guess_the_number.guessnumber", "guess_the_number")(),
            ),
        ),
        (
            "Pong (2 Players)",
            lambda: _run_game("Pong", lambda: _load_attr("pong.ponggame", "play_pong")()),
        ),
        (
            "Quiz",
            lambda: _run_game("Quiz", lambda: _load_attr("quiz.quiz", "game")()),
        ),
        (
            "Snake",
            lambda: _run_game("Snake", lambda: _load_attr("snake.snakegame", "run_game")()),
        ),
        (
            "Sudoku",
            lambda: _run_game("Sudoku", lambda: _load_attr("sudoku.sudoku", "play_sudoku")()),
        ),
        (
            "Jump and Run",
            lambda: _run_game(
                "Jump and Run", lambda: _load_attr("jump_and_run.jumpandrun", "jumpandrun")()
            ),
        ),
        (
            "Sudoku Board",
            lambda: _run_game(
                "Sudoku Board",
                lambda: _load_attr("sudoku.sudoku_easy", "play_sudoku_board")(),
            ),
        ),
    ]

    bw_games = [
        (
            "Black Jack",
            lambda: _run_game(
                "Blackjack", lambda: _load_attr("black_jack.blackjack", "play_blackjack")()
            ),
        ),
        (
            "Rock, Paper and Scissors",
            lambda: _run_game(
                "Rock Paper Scissors",
                lambda: _load_attr("rock_paper_sissirs.rockpapersissors", "rock_paper_scissors")(),
            ),
        ),
        (
            "Advent calendar",
            lambda: _run_game(
                "Weihnachtskalender",
                lambda: _load_attr("spezial_jahreszeiten.weihnachtskalender", "play_kalendar")(),
            ),
        ),
        (
            "Tic Tac Toe",
            lambda: _run_game(
                "Tic Tac Toe",
                lambda: _load_attr("tic_tac_toe.tictactoe", "play_tictactoe")(),
            ),
        ),
        ("Matheaufgaben", _play_zahlenraten_with_score),
        (
            "Tic Tac Toe Board",
            lambda: _run_game(
                "Tic Tac Toe Board",
                lambda: _load_attr("tic_tac_toe.tictactoe_board", "play_board")(),
            ),
        ),
    ]

    playgame = True
    try:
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
                print("\n" * 10)
                action = _choose_from_list("Black & White Games", bw_games)
                if callable(action):
                    action()

            elif choice_one == "q":
                print("Thanks for playing our Arcade Games!")
                show_thanks_animation()
                playgame = False

            else:
                print(
                    'Please enter "C" for Color Games, "B" for Black & White Games or "Q" to Quit.'
                )
    finally:
        _reset_pygame()


if __name__ == "__main__":
    main()