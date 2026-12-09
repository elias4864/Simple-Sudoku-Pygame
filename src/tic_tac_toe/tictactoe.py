from pathlib import Path
import time

import pygame

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent.parent

RESET = "\033[0m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
RED = "\033[91m"
BOLD = "\033[1m"

# Rectangle Cell for Tic Tac Toe
RECT = (
    f"{CYAN}{BOLD}╔══════════════════════════════════════╗{RESET}\n"
    f"{CYAN}{BOLD}║{RESET}   {YELLOW}{BOLD}TIC-TAC-TOE{RESET}  {GREEN}•{RESET}  {RED}X{RESET} {CYAN}vs{RESET} {YELLOW}O{RESET}   {CYAN}•{RESET}  {GREEN}0-2{RESET}   {CYAN}{BOLD}║{RESET}\n"
    f"{CYAN}{BOLD}╚══════════════════════════════════════╝{RESET}"
)

WIN_IMAGE_PATH = BASE_DIR / "Win.jpg"
LOST_IMAGE_PATH = BASE_DIR / "Lost.jpg"


def _find_sound(filename: str, fallback_patterns: list[str]) -> Path:
    for folder in (BASE_DIR, BASE_DIR.parent, ROOT_DIR):
        direct = folder / filename
        if direct.exists():
            return direct

    for pattern in fallback_patterns:
        matches = list(ROOT_DIR.rglob(pattern))
        if matches:
            return matches[0]

    return ROOT_DIR / filename


def find_win_sound() -> Path:
    return _find_sound(
        "emand_edroff-victory-bell-success-fanfare-576275.mp3",
        ["*victory-bell*.mp3", "*win*.mp3"],
    )


def find_gameover_sound() -> Path:
    return _find_sound(
        "koiroylers-game-over-voice-355993.mp3",
        ["*game-over*.mp3", "*gameover*.mp3"],
    )


def find_tie_sound() -> Path:
    return _find_sound(
        "chisper-gentle-reminder-chime-638363.mp3",
        ["*chime*.mp3", "*reminder*.mp3"],
    )


WIN_SOUND_PATH = find_win_sound()
GAMEOVER_SOUND_PATH = find_gameover_sound()
TIE_SOUND_PATH = find_tie_sound()


def _load_win_image():
    if not WIN_IMAGE_PATH.exists():
        return None
    try:
        img = pygame.image.load(str(WIN_IMAGE_PATH)).convert()
        return pygame.transform.scale(img, (WIDTH, HEIGHT))
    except pygame.error:
        return None


def _load_lost_image():
    if not LOST_IMAGE_PATH.exists():
        return None
    try:
        img = pygame.image.load(str(LOST_IMAGE_PATH)).convert()
        return pygame.transform.scale(img, (WIDTH, HEIGHT))
    except pygame.error:
        return None



def _ensure_mixer() -> bool:
    if pygame.mixer.get_init() is not None:
        return True
    try:
        pygame.init()
        pygame.mixer.init()
        return pygame.mixer.get_init() is not None
    except pygame.error as err:
        print(f"{RED}[Sound] Mixer-Init fehlgeschlagen: {err}{RESET}")
        return False

def _play_sound_file(path: Path | None, label: str = "Sound", volume: float = 0.7) -> None:
    if path is None:
        return
    if not path.exists():
        print(f"{YELLOW}[Sound] {label}-Datei nicht gefunden: {path}{RESET}")
        return
    if not _ensure_mixer():
        return

    # 1. Versuch über Sound-Objekt
    try:
        sound = pygame.mixer.Sound(str(path))
        sound.set_volume(volume)
        channel = sound.play()
        if channel is not None:
            while channel.get_busy():
                time.sleep(0.05)
            return
    except pygame.error:
        pass

    # 2. Fallback über pygame.mixer.music
    try:
        pygame.mixer.music.load(str(path))
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.05)
    except pygame.error as err:
        print(f"{RED}[Sound] Konnte {label} nicht abspielen ({path.name}): {err}{RESET}")

def _ensure_mixer() -> bool:
    if pygame.mixer.get_init() is not None:
        return True
    try:
        pygame.mixer.init()
        return True
    except pygame.error as err:
        print(f"{RED}[Sound] Mixer-Init fehlgeschlagen: {err}{RESET}")
        return False


def _load_sound(path: Path, label: str = "Sound"):
    if not path.exists():
        print(f"{YELLOW}[Sound] {label}-Datei nicht gefunden: {path}{RESET}")
        return None
    if not _ensure_mixer():
        return None
    try:
        return pygame.mixer.Sound(str(path))
    except pygame.error as err:
        print(f"{RED}[Sound] Konnte {label} nicht laden ({path.name}): {err}{RESET}")
        return None


def _load_win_sound():
    return _load_sound(WIN_SOUND_PATH, "Win")


def _load_gameover_sound():
    return _load_sound(GAMEOVER_SOUND_PATH, "GameOver")


def _load_tie_sound():
    return _load_sound(TIE_SOUND_PATH, "Tie")


def _play_sound(sound, volume: float = 0.7, wait_for_finish: bool = True) -> None:
    if sound is None:
        return
    try:
        sound.set_volume(volume)
        channel = sound.play()
        if wait_for_finish and channel is not None:
            while channel.get_busy():
                time.sleep(0.05)
    except pygame.error as err:
        print(f"{RED}[Sound] Wiedergabefehler: {err}{RESET}")


def print_board(board: list[list[str]]) -> None:
    for row in board:
        colored_cells = []
        for cell in row:
            if cell == "X":
                colored_cells.append(f"{RED}{BOLD}X{RESET}")
            elif cell == "O":
                colored_cells.append(f"{YELLOW}{BOLD}O{RESET}")
            else:
                colored_cells.append(" ")
        print(" " + " | ".join(colored_cells))
        print(f"{CYAN}{'-' * 9}{RESET}")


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
    print(RECT)
    board = [[" " for _ in range(3)] for _ in range(3)]
    player = "X"
    moves = 0

    win_sound = _load_win_sound()
    gameover_sound = _load_gameover_sound()
    tie_sound = _load_tie_sound()

    while moves < 9:
        print_board(board)
        player_color = RED if player == "X" else YELLOW
        try:
            raw_input = input(
                f"{player_color}{BOLD}Player {player}{RESET}, enter row and column (0-2, e.g. '1 1'): "
            ).strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n{RED}{BOLD}Game aborted!{RESET}")
            _play_sound(gameover_sound)
            return

        parts = raw_input.split()

        if len(parts) != 2:
            print(f"{RED}Please enter TWO numbers separated by a space (e.g. '1 1').{RESET}")
            continue

        try:
            row, col = int(parts[0]), int(parts[1])
        except ValueError:
            print(f"{RED}Invalid input! Please enter numbers between 0 and 2.{RESET}")
            continue

        if not (0 <= row <= 2 and 0 <= col <= 2):
            print(f"{RED}Row and column must be between 0 and 2!{RESET}")
            continue

        if board[row][col] == " ":
            board[row][col] = player
            moves += 1
            if check_winner(board, player):
                print_board(board)
                print(f"{GREEN}{BOLD}Player {player} wins!{RESET}")
                print("Thanks for playing Tic-Tac-Toe")
                _play_sound(win_sound)
                return
            player = "O" if player == "X" else "X"
        else:
            print(f"{YELLOW}Invalid move! Cell is already taken, try again.{RESET}")

    print_board(board)
    print(f"{CYAN}{BOLD}It's a tie!{RESET}")
    _play_sound(tie_sound)


if __name__ == "__main__":
    play_tictactoe()