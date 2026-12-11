from pathlib import Path
import random
import pygame

CARD_CATEGORIES = ["Hearts", "Diamonds", "Clubs", "Spades"]
CARDS_LIST = [
    "Ace",
    "2",
    "3",
    "4",
    "5",
    "6",
    "7",
    "8",
    "9",
    "10",
    "Jack",
    "Queen",
    "King",
]

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent.parent  # C:\Users\elias\Sudoku
ASSET_DIR = PROJECT_ROOT / "assets"
IMAGES_DIR = ASSET_DIR / "images"
SOUNDS_DIR = ASSET_DIR / "sounds"


def _find_asset(filename: str, patterns: tuple[str, ...]) -> Path:
    search_roots = [
        IMAGES_DIR,
        SOUNDS_DIR,
        ASSET_DIR,
        BASE_DIR,
        BASE_DIR / "assets",
        BASE_DIR / "sounds",
        BASE_DIR / "images",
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
    return IMAGES_DIR / filename


WIN_IMAGE_PATH = _find_asset("Win.jpg", ("*win*.jpg", "*win*.jpeg", "*win*.png"))
LOST_IMAGE_PATH = _find_asset(
    "Lost.jpg",
    ("*lost*.jpg", "*lost*.jpeg", "*lost*.png", "*gameover*.jpg", "*gameover*.png"),
)
THANKS_IMAGE_PATH = _find_asset(
    "Thanks.gif",
    ("*thanks*.gif", "*thanks*.jpg", "*thanks*.png"),
)


def find_win_sound() -> Path:
    return _find_asset(
        "emand_edroff-victory-bell-success-fanfare-576275.mp3",
        ("*victory-bell*.mp3", "*victory*.mp3", "*win*.mp3"),
    )


def find_gameover_sound() -> Path:
    return _find_asset(
        "koiroylers-game-over-voice-355993.mp3",
        ("*game-over*.mp3", "*gameover*.mp3", "*game_over*.mp3"),
    )


WIN_SOUND_PATH = find_win_sound()
GAMEOVER_SOUND_PATH = find_gameover_sound()




def _show_result_image(image_path: Path, title: str, duration_ms: int = 3000) -> None:
    if not image_path.exists():
        print(f"Bild nicht gefunden: {image_path}")
        return

    pygame.display.init()
    try:
        width, height = 600, 450
        screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption(title)

        gif_frames = (
            _load_gif_frames(image_path, width, height)
            if image_path.suffix.lower() == ".gif"
            else None
        )

        start_ms = pygame.time.get_ticks()
        clock = pygame.time.Clock()

        if gif_frames:
            frame_idx = 0
            last_frame_ms = start_ms
            screen.blit(gif_frames[0][0], (0, 0))
            pygame.display.flip()

            while pygame.time.get_ticks() - start_ms < duration_ms:
                now_ms = pygame.time.get_ticks()
                for event in pygame.event.get():
                    if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                        return

                _, frame_delay = gif_frames[frame_idx]
                if now_ms - last_frame_ms >= frame_delay:
                    frame_idx = (frame_idx + 1) % len(gif_frames)
                    last_frame_ms = now_ms
                    screen.blit(gif_frames[frame_idx][0], (0, 0))
                    pygame.display.flip()

                clock.tick(60)
        else:
            raw_img = pygame.image.load(str(image_path))
            img = (
                raw_img.convert_alpha()
                if image_path.suffix.lower() in (".png", ".gif")
                else raw_img.convert()
            )
            try:
                scaled = pygame.transform.smoothscale(img, (width, height))
            except ValueError:
                scaled = pygame.transform.scale(img, (width, height))

            screen.blit(scaled, (0, 0))
            pygame.display.flip()

            while pygame.time.get_ticks() - start_ms < duration_ms:
                for event in pygame.event.get():
                    if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                        return
                clock.tick(30)
    except pygame.error as exc:
        print(f"Fehler beim Anzeigen von {image_path}: {exc}")
    finally:
        pygame.display.quit()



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

def _ensure_mixer() -> bool:
    if pygame.mixer.get_init() is not None:
        return True
    try:
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.mixer.init()
        return pygame.mixer.get_init() is not None
    except pygame.error as exc:
        print(f"Sound-Mixer konnte nicht initialisiert werden: {exc}")
        return False


def _load_win_sound() -> pygame.mixer.Sound | None:
    if not WIN_SOUND_PATH.exists() or not _ensure_mixer():
        print(f"Win-Sound nicht gefunden oder Mixer inaktiv: {WIN_SOUND_PATH}")
        return None
    try:
        return pygame.mixer.Sound(str(WIN_SOUND_PATH))
    except pygame.error as exc:
        print(f"Fehler beim Laden des Win-Sounds: {exc}")
        return None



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


def _load_gameover_sound() -> pygame.mixer.Sound | None:
    if not GAMEOVER_SOUND_PATH.exists() or not _ensure_mixer():
        print(f"Game-Over-Sound nicht gefunden oder Mixer inaktiv: {GAMEOVER_SOUND_PATH}")
        return None
    try:
        return pygame.mixer.Sound(str(GAMEOVER_SOUND_PATH))
    except pygame.error as exc:
        print(f"Fehler beim Laden des Game-Over-Sounds: {exc}")
        return None


def _play_sound(sound: pygame.mixer.Sound | None) -> None:
    if sound is not None and _ensure_mixer():
        sound.stop()
        sound.play()


def create_deck() -> list[tuple[str, str]]:
    deck = [
        (card, category)
        for category in CARD_CATEGORIES
        for card in CARDS_LIST
    ]
    random.shuffle(deck)
    return deck


def card_value(card: tuple[str, str]) -> int:
    rank = card[0]
    if rank in ("Jack", "Queen", "King"):
        return 10
    if rank == "Ace":
        return 11
    return int(rank)


def calculate_score(cards: list[tuple[str, str]]) -> int:
    score = sum(card_value(card) for card in cards)
    aces = sum(1 for card in cards if card[0] == "Ace")
    while score > 21 and aces > 0:
        score -= 10
        aces -= 1
    return score


def format_cards(cards: list[tuple[str, str]]) -> str:
    return ", ".join(f"{rank} of {suit}" for rank, suit in cards)


def play_blackjack() -> None:
    _ensure_mixer()
    win_sound = _load_win_sound()
    gameover_sound = _load_gameover_sound()

    print("\n=== Welcome to Blackjack ===\n")

    try:
        while True:
            deck = create_deck()
            player_cards = [deck.pop(), deck.pop()]
            dealer_cards = [deck.pop(), deck.pop()]
            player_busted = False

            # Sofortiger Blackjack prüfen
            if calculate_score(player_cards) == 21 and calculate_score(dealer_cards) == 21:
                print("Both you and the dealer have Blackjack! It's a tie.")
                print("Player:", format_cards(player_cards))
                print("Dealer:", format_cards(dealer_cards))
            elif calculate_score(player_cards) == 21:
                print("Blackjack! You win immediately!")
                print("Your cards:", format_cards(player_cards))
                _play_sound(win_sound)
                _show_result_image(WIN_IMAGE_PATH, "Blackjack - Gewonnen(Won)!")
            else:
                while True:
                    player_score = calculate_score(player_cards)
                    dealer_visible_score = calculate_score([dealer_cards[0]])

                    print("Your cards:", format_cards(player_cards), f"(Score: {player_score})")
                    print(
                        "Dealer shows:",
                        f"{dealer_cards[0][0]} of {dealer_cards[0][1]}",
                        f"(Value: {dealer_visible_score})",
                    )

                    if player_score == 21:
                        print("You reached 21! Standing automatically.\n")
                        break

                    choice = (
                        input('Action? ["h" / "play" to hit, "s" / "stop" to stand]: ')
                        .strip()
                        .lower()
                    )

                    if choice in ("h", "play", "hit"):
                        new_card = deck.pop()
                        player_cards.append(new_card)
                        player_score = calculate_score(player_cards)
                        print(f"Drew: {new_card[0]} of {new_card[1]} -> Score: {player_score}\n")

                        if player_score > 21:
                            player_busted = True
                            print("Bust! Over 21. Dealer wins.,you lose")

                            print(
                                "Final cards:",
                                format_cards(player_cards),
                                f"(Score: {player_score})\n",
                            )
                            _play_sound(gameover_sound)
                            _show_result_image(LOST_IMAGE_PATH, "Blackjack - Verloren!")
                            break
                    elif choice in ("s", "stop", "stand"):
                        print()
                        break
                    else:
                        print('Invalid input. Enter "play" (or "h") or "stop" (or "s").\n')

                if not player_busted:
                    dealer_score = calculate_score(dealer_cards)
                    print("Dealer reveals:", format_cards(dealer_cards), f"(Score: {dealer_score})")

                    while dealer_score < 17:
                        new_card = deck.pop()
                        dealer_cards.append(new_card)
                        dealer_score = calculate_score(dealer_cards)
                        print(
                            f"Dealer draws {new_card[0]} of {new_card[1]} -> Score: {dealer_score}"
                        )

                    print()
                    player_score = calculate_score(player_cards)

                    if dealer_score > 21:
                        print("Dealer busts! You win!")
                        _play_sound(win_sound)
                        _show_result_image(WIN_IMAGE_PATH, "Blackjack - Gewonnen!")
                    elif player_score > dealer_score:
                        print("You win! Higher score than dealer.")
                        _play_sound(win_sound)
                        _show_result_image(WIN_IMAGE_PATH, "Blackjack - Gewonnen!")
                    elif dealer_score > player_score:
                        print("Dealer wins! Higher score than yours.")
                        _play_sound(gameover_sound)
                        _show_result_image(LOST_IMAGE_PATH, "Blackjack - Verloren!")
                    else:
                        print("Push! It's a tie.")

                    print(f"Final Player: {format_cards(player_cards)} ({player_score})")
                    print(f"Final Dealer: {format_cards(dealer_cards)} ({dealer_score})")

            again = input('\nPlay another round? ["y" / "n"]: ').strip().lower()
            if again not in ("y", "j", "yes", "ja"):
                print("Thanks for playing Blackjack!")

                _show_result_image(THANKS_IMAGE_PATH, "Thanks for playing!", duration_ms=2500)
                break
            print()
    finally:
        if pygame.mixer.get_init() is not None:
            pygame.mixer.quit()


if __name__ == "__main__":
    play_blackjack()