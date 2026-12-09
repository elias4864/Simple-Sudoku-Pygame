def print_board(board: list[list[str]]) -> None:
    for row in board:
        print(" | ".join(row))
        print("-" * 9)


def check_winner(board: list[list[str]], player: str) -> bool:
    for row in board:
        if all(s == player for s in row):
            return True

    for col in range(3):
        if all(board[row][col] == player for row in range(3)):
            return True

    if all(board[i][i] == player for i in range(3)) or all(
        board[i][2 - i] == player for i in range(3)
    ):
        return True

    return False


def play_tictactoe() -> None:
    board = [[" " for _ in range(3)] for _ in range(3)]
    player = "X"
    moves = 0

    while moves < 9:
        print_board(board)
        raw_input = input(f"Player {player}, enter row and column (0-2, e.g. '1 1'): ").strip()
        parts = raw_input.split()

        if len(parts) != 2:
            print("Please enter TWO numbers separated by a space (e.g. '1 1').")
            continue

        try:
            row, col = int(parts[0]), int(parts[1])
        except ValueError:
            print("Invalid input! Please enter numbers between 0 and 2.")
            continue

        if not (0 <= row <= 2 and 0 <= col <= 2):
            print("Row and column must be between 0 and 2!")
            continue

        if board[row][col] == " ":
            board[row][col] = player
            moves += 1
            if check_winner(board, player):
                print_board(board)
                print(f"Player {player} wins!")
                print("Thanks for playing Tic-Tac-Toe")

                return
            player = "O" if player == "X" else "X"
        else:
            print("Invalid move! Cell is already taken, try again.")

    print_board(board)
    print("It's a tie!")


if __name__ == "__main__":
    play_tictactoe()