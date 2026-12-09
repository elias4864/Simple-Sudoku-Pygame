from random import choice

WIN_SCORE = 10


def _print_match_result(player_score: int, computer_score: int) -> None:
    print(f"Final score: you {player_score}, computer {computer_score}.")
    if player_score > computer_score:
        print("Player has won overall!")
    elif computer_score > player_score:
        print("Computer has won overall!")
    else:
        print("Overall match is a tie!")


def rock_paper_scissors():
    choices = ("rock", "paper", "scissors", "well", "feather")
    beats = {
        "rock": {"scissors", "feather"},
        "paper": {"rock", "well"},
        "scissors": {"paper", "feather"},
        "well": {"rock", "scissors"},
        "feather": {"paper", "well"},
    }
    player_score = 0
    computer_score = 0

    print(f"Welcome to Rock, Paper, Scissors, Well, Feather! (First to {WIN_SCORE})")

    while True:
        player = (
            input("rock, paper, scissors, well, feather or quit: ")
            .strip()
            .lower()
        )

        if player == "quit":
            _print_match_result(player_score, computer_score)
            break

        if player not in choices:
            print("Invalid choice. Choose rock, paper, scissors, well, feather or quit.")
            continue

        computer = choice(choices)
        print(f"Computer chose {computer}.")

        if player == computer:
            print("Draw.")
        elif computer in beats[player]:
            player_score += 1
            print("You win this round.")
        else:
            computer_score += 1
            print("Computer wins this round.")

        print(f"Score -> You: {player_score} | Computer: {computer_score}")
        print("Thanks for Playing Rock Paper Scissors")

        if player_score >= WIN_SCORE or computer_score >= WIN_SCORE:
            _print_match_result(player_score, computer_score)
            break
