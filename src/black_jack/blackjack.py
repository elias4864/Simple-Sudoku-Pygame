import json
import random
from pathlib import Path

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


DIFFICULTY_LEVELS = {
    "1": {
        "name": "Leicht (Easy)",
        "start_bankroll": 1500,
        "num_decks": 2,
        "target_bankroll": 2000,
        "payout_multiplier": 1.0,
        "dealer_hits_soft_17": False,
        "min_bet": 10,
    },
    "2": {
        "name": "Mittel (Medium)",
        "start_bankroll": 1000,
        "num_decks": 4,
        "target_bankroll": 2500,
        "payout_multiplier": 1.0,
        "dealer_hits_soft_17": True,
        "min_bet": 25,
    },
    "3": {
        "name": "Schwer (Hard)",
        "start_bankroll": 500,
        "num_decks": 6,
        "target_bankroll": 3500,
        "payout_multiplier": 1.25,
        "dealer_hits_soft_17": True,
        "min_bet": 50,
    },
}


def create_shoe(num_decks: int = 1) -> list[tuple[str, str]]:
    shoe = [
        (card, category)
        for _ in range(max(1, num_decks))
        for category in CARD_CATEGORIES
        for card in CARDS_LIST
    ]
    random.shuffle(shoe)
    return shoe


def is_soft_hand(cards: list[tuple[str, str]]) -> bool:
    total_with_ace_11 = sum(card_value(c) for c in cards)
    has_ace = any(c[0] == "Ace" for c in cards)
    return has_ace and total_with_ace_11 <= 21 and calculate_score(cards) == total_with_ace_11


def choose_difficulty() -> dict:
    print("\nWähle eine Schwierigkeitsstufe:")
    for key, cfg in DIFFICULTY_LEVELS.items():
        print(
            f"[{key}] {cfg['name']} | Start: {cfg['start_bankroll']} | "
            f"Ziel: {cfg['target_bankroll']} | Decks: {cfg['num_decks']} | "
            f"Mindesteinsatz: {cfg['min_bet']}"
        )

    while True:
        choice = input("Stufe (1-3): ").strip()
        if choice in DIFFICULTY_LEVELS:
            selected = DIFFICULTY_LEVELS[choice]
            print(f"Gewählt: {selected['name']}\n")
            return selected
        print("Bitte 1, 2 oder 3 eingeben.")

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent.parent
ASSET_DIR = PROJECT_ROOT / "assets"
IMAGES_DIR = ASSET_DIR / "images"
SOUNDS_DIR = ASSET_DIR / "sounds"
STATS_PATH = BASE_DIR / "blackjack_stats.json"


def load_stats() -> dict[str, int]:
    """Lädt gespeicherte Blackjack-Statistiken aus JSON."""
    defaults = {
        "hands_played": 0,
        "wins": 0,
        "losses": 0,
        "pushes": 0,
        "blackjacks": 0,
        "surrenders": 0,
        "best_bankroll": 0,
        "current_streak": 0,
        "best_streak": 0,
    }
    if not STATS_PATH.exists():
        return defaults
    try:
        data = json.loads(STATS_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {k: int(data.get(k, v)) for k, v in defaults.items()}
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        pass
    return defaults


def save_stats(stats: dict[str, int]) -> None:
    """Speichert Blackjack-Statistiken persistent in JSON."""
    try:
        STATS_PATH.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    except OSError as exc:
        print(f"Hinweis: Statistiken konnten nicht gespeichert werden ({exc}).")


def record_outcome(stats: dict[str, int], outcome: str, bankroll: int) -> None:
    """Aktualisiert Gewinnserie, Statistiken und Bestwert."""
    stats["hands_played"] += 1
    if outcome in ("win", "blackjack"):
        stats["wins"] += 1
        if outcome == "blackjack":
            stats["blackjacks"] += 1
        stats["current_streak"] += 1
        stats["best_streak"] = max(stats["best_streak"], stats["current_streak"])
    elif outcome == "push":
        stats["pushes"] += 1
    elif outcome == "surrender":
        stats["surrenders"] += 1
        stats["losses"] += 1
        stats["current_streak"] = 0
    else:
        stats["losses"] += 1
        stats["current_streak"] = 0
    stats["best_bankroll"] = max(stats["best_bankroll"], bankroll)
    save_stats(stats)


def print_stats(stats: dict[str, int]) -> None:
    """Gibt eine kompakte Übersicht der bisherigen Blackjack-Statistiken aus."""
    played = stats["hands_played"]
    win_rate = (stats["wins"] / played * 100.0) if played > 0 else 0.0
    print("\n--- Blackjack-Statistiken ---")
    print(f"  Gespielte Hände : {played}")
    print(f"  Siege / Verl.   : {stats['wins']} / {stats['losses']} (Push: {stats['pushes']}, Rate: {win_rate:.1f}%)")
    print(f"  Blackjacks      : {stats['blackjacks']} | Aufgegeben: {stats['surrenders']}")
    print(f"  Aktuelle Serie  : {stats['current_streak']} (Rekord: {stats['best_streak']})")
    print(f"  Bestes Guthaben : {stats['best_bankroll']}")
    print("-----------------------------\n")


def can_split_hand(cards: list[tuple[str, str]], bankroll: int, bet: int) -> bool:
    """Prüft, ob eine 2-Karten-Hand geteilt (Split) werden kann."""
    return len(cards) == 2 and card_value(cards[0]) == card_value(cards[1]) and bankroll >= bet


def get_strategy_hint(
    player_cards: list[tuple[str, str]],
    dealer_up_card: tuple[str, str],
    can_double: bool,
    can_split: bool,
) -> str:
    """Gibt eine einfache Basis-Strategie-Empfehlung für den aktuellen Zug."""
    total = calculate_score(player_cards)
    dealer_val = card_value(dealer_up_card)
    soft = is_soft_hand(player_cards)

    if can_split:
        pair_val = card_value(player_cards[0])
        if pair_val in (11, 8):
            return "Split (P): Asse und Achter sollte man fast immer teilen!"
        if pair_val in (2, 3, 7) and 2 <= dealer_val <= 7:
            return "Split (P): Gutes Paar gegen diese Dealer-Karte."
        if pair_val == 6 and 2 <= dealer_val <= 6:
            return "Split (P): Gegen schwachen Dealer aufteilen."
        if pair_val == 9 and dealer_val not in (7, 10, 11):
            return "Split (P): Starke Ausgangslage mit zwei Händen."

    if soft:
        if total >= 19:
            return "Stand (S): Soft 19+ ist bereits sehr stark."
        if total == 18:
            if can_double and 3 <= dealer_val <= 6:
                return "Double (D): Soft 18 gegen schwachen Dealer verdoppeln."
            return "Stand (S)" if dealer_val <= 8 else "Hit (H)"
        if can_double and 4 <= dealer_val <= 6 and total >= 15:
            return "Double (D): Gute Chance zum Verdoppeln mit Soft-Hand."
        return "Hit (H): Mit Soft-Hand kannst du risikofrei ziehen."

    if total >= 17:
        return "Stand (S): Bei 17 oder mehr ist Stehenbleiben sicherer."
    if 13 <= total <= 16:
        return "Stand (S): Dealer muss ziehen und könnte überkaufen." if 2 <= dealer_val <= 6 else "Hit (H): Gegen starke Dealer-Karte weiterziehen."
    if total == 12:
        return "Stand (S)" if 4 <= dealer_val <= 6 else "Hit (H)"
    if total == 11 and can_double:
        return "Double (D): 11 ist ideal zum Verdoppeln!"
    if total == 10 and can_double and dealer_val <= 9:
        return "Double (D): Gute Verdopplungschance."
    if total == 9 and can_double and 3 <= dealer_val <= 6:
        return "Double (D): Gegen schwachen Dealer verdoppeln."
    return "Hit (H): Noch sicher Platz bis 21."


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

WELCOME_PATH = _find_asset(
    "Welcome.gif",
    ("*welcome*.gif", "*welcome*.jpg", "*welcome*.jpeg", "*welcome*.png", "*start*.gif", "*start*.png"),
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


def find_welcome_sound() -> Path:
    return _find_asset(
        "freesound_community-game-start-6104.mp3",
        (
            "*game-start*.mp3",
            "*game_start*.mp3",
            "*start*.mp3",
            "*welcome*.mp3",
            "*begin*.mp3",
            "*start*.wav",
            "*welcome*.wav",
        ),
    )


WELCOME_SOUND_PATH = find_welcome_sound()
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


def _load_welcome_sound() -> pygame.mixer.Sound | None:
    return _load_sound_from_path(WELCOME_SOUND_PATH, "Welcome")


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
    welcome_sound = _load_welcome_sound()
    gameover_sound = _load_gameover_sound()
    stats = load_stats()

    _play_sound(welcome_sound)
    _show_result_image(WELCOME_PATH, "Welcome to Blackjack!", duration_ms=2200)
    print("\n=== Welcome to Blackjack ===\n")

    level = choose_difficulty()
    bankroll = level["start_bankroll"]
    min_bet = level["min_bet"]
    target_bankroll = level["target_bankroll"]
    stats["best_bankroll"] = max(stats["best_bankroll"], bankroll)
    last_bet = min_bet
    shoe = create_shoe(level["num_decks"])
    target_celebrated = False

    try:
        while bankroll >= min_bet:
            if len(shoe) < 15:
                shoe = create_shoe(level["num_decks"])
                print("Neuer Karten-Schuh wurde gemischt.\n")

            streak_info = f" | Serie: {stats['current_streak']}" if stats["current_streak"] > 0 else ""
            print(f"Aktuelles Guthaben: {bankroll} (Ziel: {target_bankroll} | Min: {min_bet}{streak_info})")
            while True:
                default_bet = min(max(min_bet, last_bet), bankroll)
                bet_input = input(
                    f"Einsatz ({min_bet}-{bankroll}, Enter={default_bet}, 'a'=All-in, 'stat'=Stats, 'q'=Beenden): "
                ).strip().lower()
                if bet_input in ("q", "quit", "exit"):
                    print(f"Thanks for playing Blackjack! Endstand: {bankroll}")
                    print_stats(stats)
                    _show_result_image(THANKS_IMAGE_PATH, "Thanks for playing!", duration_ms=2500)
                    return
                if bet_input in ("stat", "stats"):
                    print_stats(stats)
                    continue
                if bet_input == "":
                    bet = default_bet
                    break
                if bet_input in ("a", "all", "allin", "max"):
                    bet = bankroll
                    break
                try:
                    bet = int(bet_input)
                    if min_bet <= bet <= bankroll:
                        break
                except ValueError:
                    pass
                print(f"Bitte eine gültige Zahl zwischen {min_bet} und {bankroll} eingeben.")

            last_bet = bet
            bankroll -= bet
            player_cards = [shoe.pop(), shoe.pop()]
            dealer_cards = [shoe.pop(), shoe.pop()]

            player_score = calculate_score(player_cards)
            dealer_score = calculate_score(dealer_cards)
            insurance_bet = 0

            # Optionale Versicherung (Insurance), wenn der Dealer ein Ass zeigt.
            if dealer_cards[0][0] == "Ace" and bankroll >= max(1, bet // 2):
                ins_cost = max(1, bet // 2)
                print(f"Dealer zeigt Ass! Versicherung (Insurance) für {ins_cost} möglich (2:1 bei Dealer-Blackjack).")
                ins_choice = input('Versicherung abschließen? ["y" / "n"]: ').strip().lower()
                if ins_choice in ("y", "j", "yes", "ja"):
                    bankroll -= ins_cost
                    insurance_bet = ins_cost
                    print(f"Versicherung abgeschlossen ({insurance_bet}).\n")

            if insurance_bet > 0:
                if dealer_score == 21:
                    ins_payout = insurance_bet * 3
                    bankroll += ins_payout
                    print(f"Dealer hat Blackjack! Versicherung zahlt +{insurance_bet * 2}!")
                else:
                    print("Dealer hat keinen Blackjack – Versicherung verloren.")

            if player_score == 21 and dealer_score == 21:
                print(f"Both you and the dealer have Blackjack! ({format_cards(dealer_cards)}) Push.")
                bankroll += bet
                record_outcome(stats, "push", bankroll)
                _play_sound(draw_sound)
                _show_result_image(DRAW_IMAGE_PATH, "Blackjack - Unentschieden (Draw)!")
            elif player_score == 21:
                win_amount = int(bet * 1.5 * level["payout_multiplier"])
                bankroll += bet + win_amount
                print(f"Blackjack! You win +{win_amount}!")
                record_outcome(stats, "blackjack", bankroll)
                _play_sound(win_sound)
                _show_result_image(WIN_IMAGE_PATH, "Blackjack - Gewonnen (Won)!")
            elif dealer_score == 21 and insurance_bet > 0:
                print(f"Dealer reveals Blackjack: {format_cards(dealer_cards)}")
                record_outcome(stats, "loss", bankroll)
                _play_sound(gameover_sound)
                _show_result_image(LOST_IMAGE_PATH, "Blackjack - Verloren!")
            else:
                hands: list[dict] = [
                    {
                        "cards": player_cards,
                        "bet": bet,
                        "busted": False,
                        "surrendered": False,
                        "is_split": False,
                    }
                ]
                hand_idx = 0
                while hand_idx < len(hands):
                    hand = hands[hand_idx]
                    cards = hand["cards"]
                    hand_label = f"Hand {hand_idx + 1}" if len(hands) > 1 else "Your cards"

                    while True:
                        h_score = calculate_score(cards)
                        soft_tag = ", Soft" if is_soft_hand(cards) else ""
                        dealer_visible_score = calculate_score([dealer_cards[0]])
                        can_double = len(cards) == 2 and bankroll >= hand["bet"]
                        can_split = len(hands) < 4 and can_split_hand(cards, bankroll, hand["bet"])
                        can_surrender = len(cards) == 2 and not hand["is_split"]

                        print(
                            f"{hand_label}: {format_cards(cards)} "
                            f"(Score: {h_score}{soft_tag}, Bet: {hand['bet']})"
                        )
                        print(
                            f"Dealer shows: {dealer_cards[0][0]} of {dealer_cards[0][1]} "
                            f"(Value: {dealer_visible_score})"
                        )

                        if h_score == 21:
                            print("You reached 21! Standing automatically.\n")
                            break

                        actions = ['"h" hit', '"s" stand']
                        if can_double:
                            actions.append('"d" double')
                        if can_split:
                            actions.append('"p" split')
                        if can_surrender:
                            actions.append('"u" surrender')
                        actions.append('"t" tipp')
                        choice = input(f"Action? [{', '.join(actions)}]: ").strip().lower()

                        if choice in ("t", "tipp", "hint"):
                            hint = get_strategy_hint(cards, dealer_cards[0], can_double, can_split)
                            print(f"💡 Strategie-Tipp: {hint}\n")
                            continue

                        if choice in ("h", "play", "hit"):
                            new_card = shoe.pop()
                            cards.append(new_card)
                            h_score = calculate_score(cards)
                            print(f"Drew: {new_card[0]} of {new_card[1]} -> Score: {h_score}\n")
                            if h_score > 21:
                                hand["busted"] = True
                                print(f"Bust! Over 21 on {hand_label}.\n")
                                break
                        elif choice in ("d", "double") and can_double:
                            bankroll -= hand["bet"]
                            hand["bet"] *= 2
                            new_card = shoe.pop()
                            cards.append(new_card)
                            h_score = calculate_score(cards)
                            print(f"Double Down! Drew: {new_card[0]} of {new_card[1]} -> Score: {h_score}\n")
                            if h_score > 21:
                                hand["busted"] = True
                                print("Bust after Double Down!\n")
                            break
                        elif choice in ("p", "split") and can_split:
                            bankroll -= hand["bet"]
                            second_card = cards.pop()
                            cards.append(shoe.pop())
                            new_hand = {
                                "cards": [second_card, shoe.pop()],
                                "bet": hand["bet"],
                                "busted": False,
                                "surrendered": False,
                                "is_split": True,
                            }
                            hand["is_split"] = True
                            hands.insert(hand_idx + 1, new_hand)
                            print(f"Split! Du spielst jetzt {len(hands)} Hände.\n")
                            if second_card[0] == "Ace":
                                print("Geteilte Asse erhalten je 1 Karte und stehen automatisch.\n")
                                break
                        elif choice in ("u", "surrender", "aufgeben") and can_surrender:
                            refund = hand["bet"] // 2
                            bankroll += refund
                            hand["surrendered"] = True
                            print(f"Aufgegeben (Surrender): {refund} zurückerhalten.\n")
                            break
                        elif choice in ("s", "stop", "stand"):
                            print()
                            break
                        else:
                            print("Ungültige Eingabe.\n")

                    hand_idx += 1

                active_hands = [h for h in hands if not h["busted"] and not h["surrendered"]]
                net_delta = 0

                if active_hands:
                    dealer_score = calculate_score(dealer_cards)
                    print(f"Dealer reveals: {format_cards(dealer_cards)} (Score: {dealer_score})")
                    while dealer_score < 17 or (
                        level["dealer_hits_soft_17"]
                        and dealer_score == 17
                        and is_soft_hand(dealer_cards)
                    ):
                        new_card = shoe.pop()
                        dealer_cards.append(new_card)
                        dealer_score = calculate_score(dealer_cards)
                        print(f"Dealer draws {new_card[0]} of {new_card[1]} -> Score: {dealer_score}")
                    print()

                for idx, hand in enumerate(hands, start=1):
                    prefix = f"Hand {idx}: " if len(hands) > 1 else ""
                    if hand["surrendered"]:
                        net_delta -= hand["bet"] - (hand["bet"] // 2)
                        record_outcome(stats, "surrender", bankroll)
                        print(f"{prefix}Aufgegeben.")
                    elif hand["busted"]:
                        net_delta -= hand["bet"]
                        record_outcome(stats, "loss", bankroll)
                        print(f"{prefix}Bust! Einsatz ({hand['bet']}) verloren.")
                    else:
                        h_score = calculate_score(hand["cards"])
                        if dealer_score > 21 or h_score > dealer_score:
                            win_amount = int(hand["bet"] * level["payout_multiplier"])
                            bankroll += hand["bet"] + win_amount
                            net_delta += win_amount
                            record_outcome(stats, "win", bankroll)
                            print(f"{prefix}Gewonnen! +{win_amount}")
                        elif dealer_score > h_score:
                            net_delta -= hand["bet"]
                            record_outcome(stats, "loss", bankroll)
                            print(f"{prefix}Dealer gewinnt! (-{hand['bet']})")
                        else:
                            bankroll += hand["bet"]
                            record_outcome(stats, "push", bankroll)
                            print(f"{prefix}Push! Einsatz zurück.")

                if net_delta > 0:
                    _play_sound(win_sound)
                    _show_result_image(WIN_IMAGE_PATH, "Blackjack - Gewonnen!")
                elif net_delta < 0:
                    _play_sound(gameover_sound)
                    _show_result_image(LOST_IMAGE_PATH, "Blackjack - Verloren!")
                else:
                    _play_sound(draw_sound)
                    _show_result_image(DRAW_IMAGE_PATH, "Blackjack - Unentschieden (Draw)!")

            if bankroll >= target_bankroll and not target_celebrated:
                target_celebrated = True
                print(f"\nZiel erreicht ({bankroll} >= {target_bankroll})! Level geschafft!")
                _play_sound(win_sound)
                _show_result_image(WIN_IMAGE_PATH, "Level Ziel erreicht!")

            if bankroll < min_bet:
                print(f"\nGuthaben ({bankroll}) unter Mindesteinsatz ({min_bet}) – Game Over!")
                print_stats(stats)
                _play_sound(gameover_sound)
                _show_result_image(LOST_IMAGE_PATH, "Blackjack - Game Over!")
                break

            again = input('\nPlay another round? ["y" / "n"]: ').strip().lower()
            if again not in ("y", "j", "yes", "ja"):
                print(f"Thanks for playing Blackjack! Endstand: {bankroll}")
                print_stats(stats)
                _show_result_image(THANKS_IMAGE_PATH, "Thanks for playing!", duration_ms=2500)
                break
            print()
    finally:
        if pygame.mixer.get_init() is not None:
            pygame.mixer.quit()

if __name__ == "__main__":
    play_blackjack()