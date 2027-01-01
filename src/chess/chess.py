from io import BytesIO
from pathlib import Path
import pygame
import requests

from main import PROJECT_ROOT
from quiz.quiz import BASE_DIR

WIDTH, HEIGHT = 1000, 900
SQUARE_SIZE = 100
BOARD_PX = 800
FPS = 60

PIECE_TYPES = ("pawn", "queen", "king", "knight", "rook", "bishop")
PIECE_URLS = {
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

CACHE_DIR = Path("assets/pieces")


def _find_asset(filename: str, patterns: tuple[str, ...]) -> Path:
    """Durchsucht alle Ordner im Root-Directory."""
    search_roots = [
        PROJECT_ROOT / "assets" / "sounds",
        PROJECT_ROOT / "assets" / "images",
        PROJECT_ROOT / "assets",
        BASE_DIR,
        BASE_DIR / "assets",
        BASE_DIR / "sounds",
        BASE_DIR / "audio",
        BASE_DIR.parent,
    ]
    seen_roots: list[Path] = []
    for root in search_roots:
        resolved = root.resolve()
        if resolved not in seen_roots and resolved.exists():
            seen_roots.append(resolved)

    for root in seen_roots:
        direct = root / filename
        if direct.exists():
            return direct
        for pattern in patterns:
            matches = list(root.rglob(pattern))
            if matches:
                return matches[0]
    return PROJECT_ROOT / "assets" / "sounds" / filename



LOGO_IMAGE_PATH = _find_asset(
    "Chess.webp",
    ("*chess*.png", "*schach*.jpeg", "*chess*.webp"),
)



def make_fallback_surface(color: str, piece: str, size: int, font: pygame.font.Font) -> pygame.Surface:
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    bg = (240, 240, 240) if color == "white" else (45, 45, 50)
    fg = (20, 20, 20) if color == "white" else (245, 245, 245)
    pygame.draw.circle(surf, bg, (size // 2, size // 2), size // 2 - 4)
    pygame.draw.circle(surf, fg, (size // 2, size // 2), size // 2 - 4, 2)
    label = piece[0].upper() if piece != "knight" else "N"
    glyph = font.render(label, True, fg)
    surf.blit(glyph, glyph.get_rect(center=(size // 2, size // 2)))
    return surf



def load_logo_image(size: tuple[int, int] | None = None) -> pygame.Surface | None:
    """Lädt das Logo sicher und gibt optional eine skalierte Surface zurück."""
    if not LOGO_IMAGE_PATH.exists():
        return None
    try:
        surface = pygame.image.load(str(LOGO_IMAGE_PATH)).convert_alpha()
        if size is not None:
            surface = pygame.transform.smoothscale(surface, size)
        return surface
    except pygame.error:
        return None


def load_piece_images(font: pygame.font.Font) -> dict[tuple[str, str], tuple[pygame.Surface, pygame.Surface]]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    images: dict[tuple[str, str], tuple[pygame.Surface, pygame.Surface]] = {}

    for (color, piece), url in PIECE_URLS.items():
        cache_file = CACHE_DIR / f"{color}_{piece}.png"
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
                surface = make_fallback_surface(color, piece, 80, font)

        piece_size = 65 if piece == "pawn" else 80
        large = pygame.transform.smoothscale(surface, (piece_size, piece_size))
        small = pygame.transform.smoothscale(surface, (42, 42))
        images[(color, piece)] = (large, small)

    return images


# ... (initial_state, ray_moves, get_pseudo_moves, is_in_check, compute_legal_options,
#      draw_board, draw_pieces, draw_captured, draw_check, draw_game_over unverändert)

def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Chess Game")

    font = pygame.font.Font("freesansbold.ttf", 20)
    medium_font = pygame.font.Font("freesansbold.ttf", 36)
    big_font = pygame.font.Font("freesansbold.ttf", 46)
    timer = pygame.time.Clock()

    piece_images = load_piece_images(font)
    logo_image = load_logo_image((180, 180))

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill((30, 30, 35))
        if logo_image is not None:
            screen.blit(logo_image, (BOARD_PX + 10, 20))

        pygame.display.flip()
        timer.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()