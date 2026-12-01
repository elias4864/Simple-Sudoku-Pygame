import random

card_categories = ["Hearts", "Diamonds", "Clubs", "Spades"]
cards_list = [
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
    "farmer"
]

#Create Desk

def create_deck():
    deck = [
        (card, category)
        for category in card_categories
        for card in cards_list
    ]
    random.shuffle(deck)
    return deck


def card_value(card):
    if card[0] in ["Jack", "Queen", "King","Ace"]:
        return 10
    if card[0] == "Ace":
        return 11
    return int(card[0])


def calculate_score(cards):
    score = sum(card_value(card) for card in cards)
    # Count Aces as 1 instead of 11 if the score would exceed 21
    aces = sum(1 for card in cards if card[0] == "Ace")
    while score > 21 and aces > 0:
        score -= 10
        aces -= 1
    return score


def play_blackjack():
    deck = create_deck()
    player_cards = [deck.pop(), deck.pop()]
    dealer_cards = [deck.pop(), deck.pop()]
    player_busted = False

    while True:
        player_score = calculate_score(player_cards)
        dealer_visible_score = card_value(dealer_cards[0])

        print("Cards Player Has:", player_cards)
        print("Score Of The Player:", player_score)
        print(
            "Dealer's Visible Card:",
            dealer_cards[0],
            f"(Value: {dealer_visible_score})",
        )
        print()

        if player_score == 21:
            print("Blackjack! Standing automatically.\n")
            break

        choice = input(
            'What do you want? ["play" to draw a card, "stop" to stand]: '
        ).strip().lower()

        if choice == "play":
            new_card = deck.pop()
            player_cards.append(new_card)
            player_score = calculate_score(player_cards)
            print("Drew:", new_card, "-> New Score:", player_score, "\n")

            if player_score > 21:
                player_busted = True
                print("Cards Player Has:", player_cards)
                print("Score Of The Player:", player_score)
                print(
                    "Dealer wins (Player Loss Because Player Score is exceeding 21)"
                )
                break
        elif choice == "stop":
            print()
            break
        else:
            print("Invalid choice. Please try again.\n")

    if player_busted:
        return

    dealer_score = calculate_score(dealer_cards)
    while dealer_score < 17:
        new_card = deck.pop()
        dealer_cards.append(new_card)
        dealer_score = calculate_score(dealer_cards)

    print("Dealer reveals cards:", dealer_cards)
    print("Dealer's Score:", dealer_score)
    print()

    if dealer_score > 21:
        print("Player wins (Dealer Loss Because Dealer Score is exceeding 21)")
    elif player_score > dealer_score:
        print("Player wins (Player Has Higher Score than Dealer)")
    elif dealer_score > player_score:
        print("Dealer wins (Dealer Has Higher Score than Player)")
    elif dealer_score > player_score:
        print("Dealer wins (Dealer Has Higher Score than Player)")
    else:
        print("It's a tie.")

    print("Final Cards - Player:", player_cards, "Score:", player_score)
    print("Final Cards - Dealer:", dealer_cards, "Score:", dealer_score)


if __name__ == "__main__":
    play_blackjack()