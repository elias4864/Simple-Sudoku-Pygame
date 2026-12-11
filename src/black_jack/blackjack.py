import random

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
    print("\n=== Welcome to Blackjack ===\n")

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
                        print("Bust! Over 21. Dealer wins.")
                        print("Final cards:", format_cards(player_cards), f"(Score: {player_score})\n")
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
                    print(f"Dealer draws {new_card[0]} of {new_card[1]} -> Score: {dealer_score}")

                print()
                player_score = calculate_score(player_cards)

                if dealer_score > 21:
                    print("Dealer busts! You win!")
                elif player_score > dealer_score:
                    print("You win! Higher score than dealer.")
                elif dealer_score > player_score:
                    print("Dealer wins! Higher score than yours.")
                else:
                    print("Push! It's a tie.")

                print(f"Final Player: {format_cards(player_cards)} ({player_score})")
                print(f"Final Dealer: {format_cards(dealer_cards)} ({dealer_score})")

        again = input('\nPlay another round? ["y" / "n"]: ').strip().lower()
        if again not in ("y", "j", "yes", "ja"):
            print("Thanks for playing Blackjack!")
            break
        print()


if __name__ == "__main__":
    play_blackjack()