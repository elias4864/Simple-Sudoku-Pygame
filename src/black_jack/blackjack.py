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
PROJECT_ROOT = BASE_DIR.parent.parent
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
DRAW_IMAGE_PATH = _find_asset(
    "Draw.gif",
    ("*draw*.gif", "*draw*.jpg", "*draw*.png", "*tie*.gif", "*tie*.jpg", "*tie*.png"),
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


def find_draw_sound() -> Path:
    return _find_asset(
        "drawn-sound.mp3",
        (
            "freesound_community-draw-sword1-44724.mp3",
            "*draw-sword*.mp3",
            "*draw*.mp3",
            "*tie*.mp3",
            "*sword*.mp3",
        ),
    )


WIN_SOUND_PATH = find_win_sound()
DRAW_SOUND_PATH = find_draw_sound()
GAMEOVER_SOUND_PATH = find_gameover_sound()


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


def _load_sound_from_path(sound_path: Path, label: str) -> pygame.mixer.Sound | None:
    if not sound_path.exists() or not _ensure_mixer():
        print(f"{label}-Sound nicht gefunden oder Mixer inaktiv: {sound_path}")
        return None
    try:
        return pygame.mixer.Sound(str(sound_path))
    except pygame.error as exc:
        print(f"Fehler beim Laden des {label}-Sounds: {exc}")
        return None


def _load_win_sound() -> pygame.mixer.Sound | None:
    return _load_sound_from_path(WIN_SOUND_PATH, "Win")


def _load_draw_sound() -> pygame.mixer.Sound | None:
    return _load_sound_from_path(DRAW_SOUND_PATH, "Draw")


def _load_gameover_sound() -> pygame.mixer.Sound | None:
    return _load_sound_from_path(GAMEOVER_SOUND_PATH, "Game-Over")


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
    draw_sound = _load_draw_sound()
    gameover_sound = _load_gameover_sound()

    bankroll = 1000
    print("\n=== Welcome to Blackjack ===\n")

    try:
        while bankroll > 0:
            print(f"Aktuelles Guthaben: {bankroll}")
            while True:
                bet_input = input(f"Einsatz (1-{bankroll}) oder 'q' zum Beenden: ").strip().lower()
                if bet_input in ("q", "quit", "exit"):
                    print("Thanks for playing Blackjack!")
                    _show_result_image(THANKS_IMAGE_PATH, "Thanks for playing!", duration_ms=2500)
                    return
                try:
                    bet = int(bet_input)
                    if 1 <= bet <= bankroll:
                        break
                except ValueError:
                    pass
                print(f"Bitte eine gültige Zahl zwischen 1 und {bankroll} eingeben.")

            bankroll -= bet
            deck = create_deck()
            player_cards = [deck.pop(), deck.pop()]
            dealer_cards = [deck.pop(), deck.pop()]
            player_busted = False
            doubled = False

            player_score = calculate_score(player_cards)
            dealer_score = calculate_score(dealer_cards)

            if player_score == 21 and dealer_score == 21:
                print("Both you and the dealer have Blackjack! Push.")
                bankroll += bet
                _play_sound(draw_sound)
                _show_result_image(DRAW_IMAGE_PATH, "Blackjack - Unentschieden (Draw)!")
            elif player_score == 21:
                payout = int(bet * 2.5)  # Einsatz zurück + 1.5x Blackjack-Bonus
                bankroll += payout
                print(f"Blackjack! You win +{payout - bet}!")
                _play_sound(win_sound)
                _show_result_image(WIN_IMAGE_PATH, "Blackjack - Gewonnen (Won)!")
            else:
                while True:
                    player_score = calculate_score(player_cards)
                    dealer_visible_score = calculate_score([dealer_cards[0]])
                    can_double = len(player_cards) == 2 and bankroll >= bet

                    print(f"Your cards: {format_cards(player_cards)} (Score: {player_score}, Bet: {bet})")
                    print(
                        f"Dealer shows: {dealer_cards[0][0]} of {dealer_cards[0][1]} "
                        f"(Value: {dealer_visible_score})"
                    )

                    if player_score == 21:
                        print("You reached 21! Standing automatically.\n")
                        break

                    prompt = 'Action? ["h" hit, "s" stand' + (', "d" double]' if can_double else ']: ')
                    choice = input(prompt).strip().lower()

                    if choice in ("h", "play", "hit"):
                        new_card = deck.pop()
                        player_cards.append(new_card)
                        player_score = calculate_score(player_cards)
                        print(f"Drew: {new_card[0]} of {new_card[1]} -> Score: {player_score}\n")
                        if player_score > 21:
                            player_busted = True
                            print("Bust! Over 21. You lose your bet.")
                            _play_sound(gameover_sound)
                            _show_result_image(LOST_IMAGE_PATH, "Blackjack - Verloren!")
                            break
                    elif choice in ("d", "double") and can_double:
                        bankroll -= bet
                        bet *= 2
                        doubled = True
                        new_card = deck.pop()
                        player_cards.append(new_card)
                        player_score = calculate_score(player_cards)
                        print(f"Double Down! Drew: {new_card[0]} of {new_card[1]} -> Score: {player_score}\n")
                        if player_score > 21:
                            player_busted = True
                            print("Bust after Double Down! You lose.")
                            _play_sound(gameover_sound)
                            _show_result_image(LOST_IMAGE_PATH, "Blackjack - Verloren!")
                        break
                    elif choice in ("s", "stop", "stand"):
                        print()
                        break
                    else:
                        print("Ungültige Eingabe.\n")

                if not player_busted:
                    dealer_score = calculate_score(dealer_cards)
                    print(f"Dealer reveals: {format_cards(dealer_cards)} (Score: {dealer_score})")
                    while dealer_score < 17:
                        new_card = deck.pop()
                        dealer_cards.append(new_card)
                        dealer_score = calculate_score(dealer_cards)
                        print(f"Dealer draws {new_card[0]} of {new_card[1]} -> Score: {dealer_score}")

                    print()
                    player_score = calculate_score(player_cards)

                    if dealer_score > 21 or player_score > dealer_score:
                        bankroll += bet * 2
                        print(f"You win +{bet}!")
                        _play_sound(win_sound)
                        _show_result_image(WIN_IMAGE_PATH, "Blackjack - Gewonnen!")
                        _load_win_sound()
                    elif dealer_score > player_score:
                        print("Dealer wins!")
                        _play_sound(gameover_sound)
                        _show_result_image(LOST_IMAGE_PATH, "Blackjack - Verloren!")
                        _load_gameover_sound()
                    else:
                        bankroll += bet
                        print("Push! Bet returned.")
                        _play_sound(draw_sound)
                        _show_result_image(DRAW_IMAGE_PATH, "Blackjack - Unentschieden (Draw)!")
                        _load_draw_sound()

            if bankroll <= 0:
                print("\nKein Guthaben mehr übrig – Bankrott!")
                _play_sound(gameover_sound)
                _show_result_image(LOST_IMAGE_PATH, "Blackjack - Kein Guthaben mehr!")
                break

            again = input('\nPlay another round? ["y" / "n"]: ').strip().lower()
            if again not in ("y", "j", "yes", "ja"):
                print(f"Thanks for playing Blackjack! Endstand: {bankroll}")
                _show_result_image(THANKS_IMAGE_PATH, "Thanks for playing!", duration_ms=2500)
                break
            print()
    finally:
        if pygame.mixer.get_init() is not None:
            pygame.mixer.quit()

if __name__ == "__main__":
    play_blackjack()