import sys
import traceback
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pygame

SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent if SRC_DIR.name == "src" else SRC_DIR

for p in (SRC_DIR, PROJECT_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))


def _reset_pygame() -> None:
    """Setzt Pygame-Display und Module sauber zurück."""
    try:
        if pygame.get_init():
            pygame.display.quit()
            pygame.quit()
    except (pygame.error, AttributeError):
        return


def _find_asset_path(*relative_candidates: str | Path) -> Path | None:
    """Sucht eine Datei über Projekt-Root, SRC_DIR und typische Asset-Ordner."""
    search_bases = [PROJECT_ROOT, SRC_DIR]
    extra_dirs = [
        Path("assets") / "images",
        Path("assets") / "gifs",
        Path("assets"),
        Path("src") / "assets" / "images",
        Path("src") / "assets" / "gifs",
        Path("src") / "assets",
    ]

    candidates: list[Path] = []
    for base in search_bases:
        for rel in relative_candidates:
            rel_path = Path(rel)
            candidates.append(base / rel_path)
            for folder in extra_dirs:
                candidates.append(base / folder / rel_path.name)

    for path in candidates:
        if path.exists():
            return path.resolve()
    return None


def _resolve_red_arcade_path() -> Path:
    found = _find_asset_path(
        Path("assets") / "images" / "red_arcade.png",
        Path("assets") / "images" / "red_arcade.jpg",
        Path("assets") / "images" / "arcade.png",
        Path("assets") / "images" / "arcade.jpg",
        Path("red_arcade.png"),
        Path("arcade.png"),
    )
    if found is not None:
        return found
    return PROJECT_ROOT / "assets" / "images" / "red_arcade.png"


RED_ARCADE_PATH: Path = _resolve_red_arcade_path()


def _resolve_arcade_logo_path() -> Path:
    """Sucht das Arcade-Logo für Start- und Endbildschirm."""
    found = _find_asset_path(
        Path("assets") / "images" / "arcade-logo.png",
        Path("assets") / "images" / "arcadecode-logo.png",
        Path("website") / "public" / "assets" / "arcadecode-logo.png",
        Path("arcade-logo.png"),
        Path("arcadecode-logo.png"),
    )
    if found is not None:
        return found
    return PROJECT_ROOT / "assets" / "images" / "arcade-logo.png"


ARCADE_LOGO_PATH: Path = _resolve_arcade_logo_path()


def _show_arcade_fallback(max_duration_ms: int = 2000) -> None:
    """Fallback-Anzeige, wenn kein Arcade-Bild gefunden oder geladen werden konnte."""
    pygame.init()
    screen = pygame.display.set_mode((640, 480))
    pygame.display.set_caption("Thanks for playing our Arcade Games")
    font_big = pygame.font.SysFont(None, 56)
    font_small = pygame.font.SysFont(None, 32)
    clock = pygame.time.Clock()
    start_ticks = pygame.time.get_ticks()

    while pygame.time.get_ticks() - start_ticks < max_duration_ms:
        for event in pygame.event.get():
            if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                _reset_pygame()
                return

        screen.fill((25, 25, 35))
        title = font_big.render("ARCADE GAMES", True, (235, 75, 75))
        subtitle = font_small.render("Thanks for playing!", True, (235, 235, 245))
        screen.blit(title, title.get_rect(center=(320, 210)))
        screen.blit(subtitle, subtitle.get_rect(center=(320, 275)))
        pygame.display.flip()
        clock.tick(60)

    _reset_pygame()


def _load_image_surface(image_path: Path, width: int, height: int) -> pygame.Surface | None:
    if not image_path.exists():
        return None

    try:
        surface = pygame.image.load(str(image_path))
        return pygame.transform.smoothscale(surface.convert_alpha(), (width, height))
    except (OSError, pygame.error, AttributeError):
        return None

    try:
        from PIL import Image

        with Image.open(image_path) as pil_img:
            rgba = pil_img.convert("RGBA")
            surface = pygame.image.frombuffer(
                rgba.tobytes(), rgba.size, "RGBA"
            ).copy()
            return pygame.transform.smoothscale(surface, (width, height))
    except (OSError, ImportError, AttributeError, ValueError):
        return None


def show_arcade_image(
    image_path: Path | None = None, max_duration_ms: int = 3000
) -> None:
    candidates = [
        p
        for p in (
            image_path,
            RED_ARCADE_PATH,
            _resolve_red_arcade_path(),
            ARCADE_LOGO_PATH,
            _resolve_arcade_logo_path(),
        )
        if p is not None
    ]

    _reset_pygame()
    surface: pygame.Surface | None = None
    resolved_path: Path | None = None

    for candidate in candidates:
        if candidate.exists():
            loaded = _load_image_surface(candidate, 640, 480)
            if loaded is not None:
                surface = loaded
                resolved_path = candidate
                break

    if surface is None:
        print("Hinweis: Kein Arcade-Bild gefunden/ladbar – nutze Fallback.")
        _show_arcade_fallback(min(max_duration_ms, 8000))
        return

    print(f"Zeige Arcade-Bild: {resolved_path}")
    pygame.init()
    screen = pygame.display.set_mode((640, 480))
    pygame.display.set_caption("Arcade Games")

    clock = pygame.time.Clock()
    start_ticks = pygame.time.get_ticks()
    running = True

    while running:
        now = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                running = False

        if now - start_ticks >= max_duration_ms:
            running = False

        screen.fill((25, 25, 35))
        screen.blit(surface, (0, 0))
        pygame.display.flip()
        clock.tick(60)

    _reset_pygame()


def _play_hangman() -> None:
    """Startet Hangman sicher über hangman.hangman (Klasse oder Funktion)."""
    try:
        mod = __import__("hangman.hangman", fromlist=["Hangman", "play_hangman"])
        if hasattr(mod, "play_hangman") and callable(mod.play_hangman):
            mod.play_hangman()
            return
        if hasattr(mod, "Hangman"):
            game = mod.Hangman()
            if hasattr(game, "main") and callable(game.main):
                game.main()
                return
    except (ImportError, AttributeError, RuntimeError, OSError) as exc:
        print(f"Hinweis: Hangman konnte nicht direkt gestartet werden ({exc}).")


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
    except (AttributeError, ImportError, RuntimeError, OSError, pygame.error, TypeError, ValueError) as exc:
        print(f"\n[{name}] Fehler beim Ausführen: {exc}")
        traceback.print_exc()
        return None
    finally:
        _reset_pygame()


def _load_zahlenraten():
    zr_path = _find_asset_path(
        Path("math") / "zahlenraten.py",
        Path("src") / "math" / "zahlenraten.py",
    )
    if zr_path is None:
        print(f"Hinweis: zahlenraten.py wurde nicht gefunden (gesucht in {SRC_DIR} / {PROJECT_ROOT}).")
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
    found = _find_asset_path(
        Path("assets") / "images" / "Thanking.gif",
        Path("assets") / "gifs" / "Thanking.gif",
        Path("black_jack") / "Thanking.gif",
        Path("Thanking.gif"),
    )
    if found is not None:
        return found

    try:
        find_asset = _load_attr("black_jack.blackjack", "_find_asset")
        path = find_asset(
            "Thanking.gif",
            ("*thanking*.gif", "*thanking*.jpg", "*thanking*.png"),
        )
        return Path(path).resolve() if path and Path(path).exists() else None
    except (OSError, AttributeError):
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
    except (OSError, pygame.error, ValueError, AttributeError):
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
        except (ImportError, AttributeError, pygame.error, OSError) as err:
            print(f"Hinweis: Danke-Bild konnte nicht angezeigt werden: {err}")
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
    except (ImportError, AttributeError):
        print("=== ARCADE GAMES ===")
        logo_path = _resolve_arcade_logo_path()
        if logo_path.exists():
            print(f"Arcade-Logo gefunden: {logo_path}")


def _choose_from_list(title: str, items: list[tuple[str, object]]) -> object:
    """Zeigt ein nummeriertes Untermenü an und gibt die gewählte Funktion oder 'BACK' zurück."""
    while True:
        print(f"\n--- {title} ---")
        for idx, (label, _) in enumerate(items, start=1):
            print(f"[{idx}] {label}")
        print("[Q] Back to main menu")

        choice = input(f"Select a game (1-{len(items)} or Q): ").strip().lower()
        if choice == "q":
            return "BACK"
        if choice.isdigit():
            num = int(choice)
            if 1 <= num <= len(items):
                return items[num - 1][1]
        print(
            f"Invalid selection. Please enter a number from 1 to {len(items)} or 'Q' to go back."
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
            "Advent Calendar Version 2",
            lambda: _run_game(
                "Weihnachtskalender Version 2",
                lambda: _load_attr(
                    "spezial_jahreszeiten.weihnachtskalender_gesamt", "play_kalendar"
                )(),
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
        (
            "Hang Man",
            lambda: _run_game("Hangman", _play_hangman),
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
                print("Thanks for playing our Arcade Games!", RED_ARCADE_PATH)
                target_img = ARCADE_LOGO_PATH if not RED_ARCADE_PATH.exists() else RED_ARCADE_PATH
                show_arcade_image(target_img)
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