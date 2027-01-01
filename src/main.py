from importlib.util import module_from_spec, spec_from_file_location
from io import BytesIO
from pathlib import Path
import sys
import traceback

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
    except Exception:
        pass


def _load_attr(module_path: str, attr_name: str):
    """Importiert ein Modul dynamisch und holt das gewünschte Attribut/Funktion."""
    mod = __import__(module_path, fromlist=[attr_name])
    return getattr(mod, attr_name)


def _play_turmrebse() -> None:
    """Methode für Turm-Based Game."""
    game = _load_attr("turm_based_games.towerdefensegame", "TowerGame").create()
    game.start_game()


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
    except Exception:
        pass

    try:
        from PIL import Image

        with Image.open(image_path) as pil_img:
            rgba = pil_img.convert("RGBA")
            surface = pygame.image.frombuffer(
                rgba.tobytes(), rgba.size, "RGBA"
            ).copy()
            return pygame.transform.smoothscale(surface, (width, height))
    except Exception:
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
    except Exception as exc:
        print(f"Hinweis: Hangman konnte nicht direkt gestartet werden ({exc}).")


def _run_game(name: str, func) -> object:
    """Führt ein gewähltes Spiel mit sauberem Pygame-Reset davor und danach aus."""
    _reset_pygame()
    try:
        return func()
    except SystemExit:
        print(f"\n[{name}] wurde beendet – zurück zum Hauptmenü.")
        return None
    except Exception as exc:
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
    except Exception:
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
    except Exception:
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
        except Exception:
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
    except Exception:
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


# --- Chess (Pygame) ---
CHESS_URLS = {
    ("black", "queen"): "https://media.geeksforgeeks.org/wp-content/uploads/20240302025946/black_queen.png",
    ("black", "king"): "https://media.geeksforgeeks.org/wp-content/uploads/20240302025948/black_king.png",
    ("black", "rook"): "https://media.geeksforgeeks.org/wp-content/uploads/20240302025345/black_rook.png",
    ("black", "bishop"): "https://media.geeksforgeeks.org/wp-content/uploads/20240302025951/black_bishop.png",
    ("black", "knight"): "https://media.geeksforgeeks.org/wp-content/uploads/20240302025947/black_knight.png",
    ("black", "pawn"): "https://media.geeksforgeeks.org/wp-content/uploads/20240302025945/black_pawn.png",
    ("white", "queen"): "https://media.geeksforgeeks.org/wp-content/uploads/20240302025952/white_queen.png",
    ("white", "king"): "https://media.geeksforgeeks.org/wp-content/uploads/20240302025943/white_king.png",
    ("white", "rook"): "https://media.geeksforgeeks.org/wp-content/uploads/20240302025949/white_rook.png",
    ("white", "bishop"): "https://media.geeksforgeeks.org/wp-content/uploads/20240302025944/white_bishop.png",
    ("white", "knight"): "https://media.geeksforgeeks.org/wp-content/uploads/20240302025325/white_knight.png",
    ("white", "pawn"): "https://media.geeksforgeeks.org/wp-content/uploads/20240302025953/white_pawn.png",
}


def _chess_fallback_surface(color: str, piece: str, size: int, font: pygame.font.Font) -> pygame.Surface:
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    bg = (240, 240, 240) if color == "white" else (45, 45, 50)
    fg = (20, 20, 20) if color == "white" else (245, 245, 245)
    pygame.draw.circle(surf, bg, (size // 2, size // 2), size // 2 - 4)
    pygame.draw.circle(surf, fg, (size // 2, size // 2), size // 2 - 4, 2)
    label = "N" if piece == "knight" else piece[0].upper()
    glyph = font.render(label, True, fg)
    surf.blit(glyph, glyph.get_rect(center=(size // 2, size // 2)))
    return surf


def _load_chess_images(font: pygame.font.Font) -> dict[tuple[str, str], tuple[pygame.Surface, pygame.Surface]]:
    cache_dir = PROJECT_ROOT / "assets" / "pieces"
    cache_dir.mkdir(parents=True, exist_ok=True)
    images: dict[tuple[str, str], tuple[pygame.Surface, pygame.Surface]] = {}

    for (color, piece), url in CHESS_URLS.items():
        cache_file = cache_dir / f"{color}_{piece}.png"
        surface = None

        if cache_file.exists():
            try:
                surface = pygame.image.load(str(cache_file)).convert_alpha()
            except pygame.error:
                surface = None

        if surface is None:
            try:
                resp = requests.get(url, timeout=5)
                resp.raise_for_status()
                raw = resp.content
                try:
                    import rembg

                    raw = rembg.remove(raw)
                except Exception:
                    pass
                cache_file.write_bytes(raw)
                surface = pygame.image.load(BytesIO(raw)).convert_alpha()
            except Exception:
                surface = _chess_fallback_surface(color, piece, 80, font)

        large_size = 65 if piece == "pawn" else 80
        images[(color, piece)] = (
            pygame.transform.smoothscale(surface, (large_size, large_size)),
            pygame.transform.smoothscale(surface, (42, 42)),
        )
    return images


def _chess_initial_state():
    back_rank = ["rook", "knight", "bishop", "king", "queen", "bishop", "knight", "rook"]
    white_pieces = back_rank + ["pawn"] * 8
    white_locations = [(x, 0) for x in range(8)] + [(x, 1) for x in range(8)]
    black_pieces = back_rank + ["pawn"] * 8
    black_locations = [(x, 7) for x in range(8)] + [(x, 6) for x in range(8)]
    return white_pieces, white_locations, black_pieces, black_locations


def _chess_ray_moves(pos, color, directions, white_locs, black_locs):
    friends = set(white_locs if color == "white" else black_locs)
    enemies = set(black_locs if color == "white" else white_locs)
    moves = []
    for dx, dy in directions:
        x, y = pos[0] + dx, pos[1] + dy
        while 0 <= x <= 7 and 0 <= y <= 7:
            target = (x, y)
            if target in friends:
                break
            moves.append(target)
            if target in enemies:
                break
            x += dx
            y += dy
    return moves


def _chess_pseudo_moves(piece, pos, color, white_locs, black_locs):
    friends = set(white_locs if color == "white" else black_locs)
    enemies = set(black_locs if color == "white" else white_locs)
    moves = []

    if piece == "pawn":
        direction = 1 if color == "white" else -1
        start_row = 1 if color == "white" else 6
        one = (pos[0], pos[1] + direction)
        if 0 <= one[1] <= 7 and one not in friends and one not in enemies:
            moves.append(one)
            two = (pos[0], pos[1] + 2 * direction)
            if pos[1] == start_row and two not in friends and two not in enemies:
                moves.append(two)
        for dx in (-1, 1):
            diag = (pos[0] + dx, pos[1] + direction)
            if 0 <= diag[0] <= 7 and 0 <= diag[1] <= 7 and diag in enemies:
                moves.append(diag)
    elif piece == "rook":
        moves = _chess_ray_moves(pos, color, [(1, 0), (-1, 0), (0, 1), (0, -1)], white_locs, black_locs)
    elif piece == "bishop":
        moves = _chess_ray_moves(pos, color, [(1, 1), (1, -1), (-1, 1), (-1, -1)], white_locs, black_locs)
    elif piece == "queen":
        moves = _chess_ray_moves(
            pos,
            color,
            [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)],
            white_locs,
            black_locs,
        )
    elif piece == "knight":
        for dx, dy in [(1, 2), (1, -2), (2, 1), (2, -1), (-1, 2), (-1, -2), (-2, 1), (-2, -1)]:
            target = (pos[0] + dx, pos[1] + dy)
            if 0 <= target[0] <= 7 and 0 <= target[1] <= 7 and target not in friends:
                moves.append(target)
    elif piece == "king":
        for dx, dy in [(1, 0), (1, 1), (1, -1), (-1, 0), (-1, 1), (-1, -1), (0, 1), (0, -1)]:
            target = (pos[0] + dx, pos[1] + dy)
            if 0 <= target[0] <= 7 and 0 <= target[1] <= 7 and target not in friends:
                moves.append(target)
    return moves


def _chess_in_check(color, white_pieces, white_locs, black_pieces, black_locs):
    pieces = white_pieces if color == "white" else black_pieces
    locs = white_locs if color == "white" else black_locs
    if "king" not in pieces:
        return False
    king_pos = locs[pieces.index("king")]
    enemy_color = "black" if color == "white" else "white"
    enemy_pieces = black_pieces if color == "white" else white_pieces
    enemy_locs = black_locs if color == "white" else white_locs
    return any(
        king_pos in _chess_pseudo_moves(p, pos, enemy_color, white_locs, black_locs)
        for p, pos in zip(enemy_pieces, enemy_locs)
    )


def _chess_legal_options(color, white_pieces, white_locs, black_pieces, black_locs):
    own_pieces = white_pieces if color == "white" else black_pieces
    own_locs = white_locs if color == "white" else black_locs
    all_legal = []
    for idx, (piece, pos) in enumerate(zip(own_pieces, own_locs)):
        legal = []
        for target in _chess_pseudo_moves(piece, pos, color, white_locs, black_locs):
            w_p, w_l = list(white_pieces), list(white_locs)
            b_p, b_l = list(black_pieces), list(black_locs)
            if color == "white":
                if target in b_l:
                    cap_i = b_l.index(target)
                    b_p.pop(cap_i)
                    b_l.pop(cap_i)
                w_l[idx] = target
            else:
                if target in w_l:
                    cap_i = w_l.index(target)
                    w_p.pop(cap_i)
                    w_l.pop(cap_i)
                b_l[idx] = target
            if not _chess_in_check(color, w_p, w_l, b_p, b_l):
                legal.append(target)
        all_legal.append(legal)
    return all_legal


def play_chess() -> None:
    """Startet das Pygame-Schachspiel."""
    pygame.init()
    width, height, sq = 1000, 900, 100
    board_px = 800
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Chess Game")

    font = pygame.font.Font("freesansbold.ttf", 20)
    medium_font = pygame.font.Font("freesansbold.ttf", 36)
    big_font = pygame.font.Font("freesansbold.ttf", 46)
    clock = pygame.time.Clock()
    images = _load_chess_images(font)

    white_pieces, white_locations, black_pieces, black_locations = _chess_initial_state()
    captured_pieces_white = []
    captured_pieces_black = []
    turn_step = 0
    selection = None
    valid_moves = []
    winner = ""
    game_over = False
    counter = 0

    white_options = _chess_legal_options("white", white_pieces, white_locations, black_pieces, black_locations)
    black_options = _chess_legal_options("black", white_pieces, white_locations, black_pieces, black_locations)

    running = True
    while running:
        clock.tick(60)
        counter = (counter + 1) % 60

        screen.fill((55, 55, 60))
        for row in range(8):
            for col in range(8):
                color = (225, 225, 230) if (row + col) % 2 == 0 else (110, 125, 145)
                pygame.draw.rect(screen, color, (col * sq, row * sq, sq, sq))

        pygame.draw.rect(screen, (85, 85, 92), (0, board_px, width, height - board_px))
        pygame.draw.rect(screen, (218, 165, 32), (0, board_px, width, height - board_px), 5)
        pygame.draw.rect(screen, (218, 165, 32), (board_px, 0, width - board_px, height), 5)

        status_text = [
            "White: Select a Piece!",
            "White: Select a Destination!",
            "Black: Select a Piece!",
            "Black: Select a Destination!",
        ]
        screen.blit(big_font.render(status_text[turn_step], True, (15, 15, 15)), (20, 825))

        for i in range(9):
            pygame.draw.line(screen, (20, 20, 20), (0, sq * i), (board_px, sq * i), 2)
            pygame.draw.line(screen, (20, 20, 20), (sq * i, 0), (sq * i, board_px), 2)

        forfeit_rect = pygame.Rect(810, 825, 175, 55)
        pygame.draw.rect(screen, (180, 65, 65), forfeit_rect, border_radius=6)
        lbl = medium_font.render("FORFEIT", True, (255, 255, 255))
        screen.blit(lbl, lbl.get_rect(center=forfeit_rect.center))

        for i, (piece, (x, y)) in enumerate(zip(white_pieces, white_locations)):
            offset = 18 if piece == "pawn" else 10
            screen.blit(images[("white", piece)][0], (x * sq + offset, y * sq + offset))
            if turn_step < 2 and selection == i:
                pygame.draw.rect(screen, (220, 40, 40), (x * sq + 2, y * sq + 2, 96, 96), 3)

        for i, (piece, (x, y)) in enumerate(zip(black_pieces, black_locations)):
            offset = 18 if piece == "pawn" else 10
            screen.blit(images[("black", piece)][0], (x * sq + offset, y * sq + offset))
            if turn_step >= 2 and selection == i:
                pygame.draw.rect(screen, (40, 110, 235), (x * sq + 2, y * sq + 2, 96, 96), 3)

        for i, piece in enumerate(captured_pieces_white):
            screen.blit(images[("black", piece)][1], (815 + (i // 16) * 48, 12 + (i % 16) * 48))
        for i, piece in enumerate(captured_pieces_black):
            screen.blit(images[("white", piece)][1], (910 + (i // 16) * 48, 12 + (i % 16) * 48))

        active_color = "white" if turn_step < 2 else "black"
        if _chess_in_check(active_color, white_pieces, white_locations, black_pieces, black_locations) and counter < 30:
            locs = white_locations if active_color == "white" else black_locations
            pieces = white_pieces if active_color == "white" else black_pieces
            kx, ky = locs[pieces.index("king")]
            rect_color = (160, 0, 0) if active_color == "white" else (0, 50, 170)
            pygame.draw.rect(screen, rect_color, (kx * sq + 2, ky * sq + 2, 96, 96), 5)

        if selection is not None:
            dot_color = (220, 40, 40) if turn_step < 2 else (40, 110, 235)
            for mx, my in valid_moves:
                pygame.draw.circle(screen, dot_color, (mx * sq + 50, my * sq + 50), 10)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not game_over:
                if forfeit_rect.collidepoint(event.pos):
                    winner = "Black" if turn_step < 2 else "White"
                    game_over = True
                    continue

                x_coord = event.pos[0] // sq
                y_coord = event.pos[1] // sq
                if not (0 <= x_coord < 8 and 0 <= y_coord < 8):
                    continue
                click_coords = (x_coord, y_coord)

                if turn_step < 2:
                    if click_coords in white_locations:
                        selection = white_locations.index(click_coords)
                        valid_moves = white_options[selection]
                        turn_step = 1
                    elif selection is not None and click_coords in valid_moves:
                        white_locations[selection] = click_coords
                        if white_pieces[selection] == "pawn" and click_coords[1] == 7:
                            white_pieces[selection] = "queen"
                        if click_coords in black_locations:
                            cap_i = black_locations.index(click_coords)
                            captured_pieces_white.append(black_pieces.pop(cap_i))
                            black_locations.pop(cap_i)
                        black_options = _chess_legal_options(
                            "black", white_pieces, white_locations, black_pieces, black_locations
                        )
                        if all(len(m) == 0 for m in black_options):
                            winner = (
                                "White (Checkmate)"
                                if _chess_in_check("black", white_pieces, white_locations, black_pieces, black_locations)
                                else "Draw (Stalemate)"
                            )
                            game_over = True
                        turn_step, selection, valid_moves = 2, None, []
                else:
                    if click_coords in black_locations:
                        selection = black_locations.index(click_coords)
                        valid_moves = black_options[selection]
                        turn_step = 3
                    elif selection is not None and click_coords in valid_moves:
                        black_locations[selection] = click_coords
                        if black_pieces[selection] == "pawn" and click_coords[1] == 0:
                            black_pieces[selection] = "queen"
                        if click_coords in white_locations:
                            cap_i = white_locations.index(click_coords)
                            captured_pieces_black.append(white_pieces.pop(cap_i))
                            white_locations.pop(cap_i)
                        white_options = _chess_legal_options(
                            "white", white_pieces, white_locations, black_pieces, black_locations
                        )
                        if all(len(m) == 0 for m in white_options):
                            winner = (
                                "Black (Checkmate)"
                                if _chess_in_check("white", white_pieces, white_locations, black_pieces, black_locations)
                                else "Draw (Stalemate)"
                            )
                            game_over = True
                        turn_step, selection, valid_moves = 0, None, []

            elif event.type == pygame.KEYDOWN and game_over and event.key == pygame.K_RETURN:
                white_pieces, white_locations, black_pieces, black_locations = _chess_initial_state()
                captured_pieces_white.clear()
                captured_pieces_black.clear()
                turn_step, selection, valid_moves = 0, None, []
                winner, game_over = "", False
                white_options = _chess_legal_options(
                    "white", white_pieces, white_locations, black_pieces, black_locations
                )
                black_options = _chess_legal_options(
                    "black", white_pieces, white_locations, black_pieces, black_locations
                )

        if game_over:
            overlay = pygame.Rect(150, 260, 500, 140)
            pygame.draw.rect(screen, (20, 20, 25), overlay, border_radius=10)
            pygame.draw.rect(screen, (218, 165, 32), overlay, 3, border_radius=10)
            t1 = big_font.render(f"{winner} wins!", True, (255, 255, 255))
            t2 = font.render("Press ENTER to restart", True, (220, 220, 220))
            screen.blit(t1, t1.get_rect(center=(400, 310)))
            screen.blit(t2, t2.get_rect(center=(400, 360)))

        pygame.display.flip()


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
        (
            "Tetris",
            lambda: _run_game(
                "Tetris",
                lambda: _load_attr("sudoku.sudoku_easy", "play_sudoku_board")(),
            ),
        ),
        (
            "Turmrebse",
            lambda: _run_game("Turmrebse", _play_turmrebse),
        ),
        (
            "Chess",
            lambda: _run_game("Chess", play_chess),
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