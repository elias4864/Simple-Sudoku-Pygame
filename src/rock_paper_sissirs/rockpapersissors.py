from random import choice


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

    while True:
        player = (
            input("rock, paper, scissors, well, feather or quit: ")
            .strip()
            .lower()
        )

        if player == "quit":
            print(f"Final score: you {player_score}, computer {computer_score}.")
            break

        if player not in choices:
            print("Invalid choice. Choose rock, paper, scissors, well or quit.")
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


