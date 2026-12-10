from pathlib import Path
from random import choice
import subprocess
import sys
import time

try:
    import pygame
except ImportError:
    pygame = None

def _find_asset(folder: Path, exact_name: str, patterns: tuple[str, ...]) -> Path:
        direct = folder / exact_name
        if direct.exists():
            return direct
        for pattern in patterns:
            matches = sorted(folder.rglob(pattern))
            if matches:
                return matches[0]
        return direct
WIN_SCORE = 10
BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[1]  # C:\Users\elias\Sudoku
ASSET_DIR = PROJECT_ROOT / "assets"

WIN_IMAGE_PATH = _find_asset(ASSET_DIR / "images", "Win.jpg", ("*win*.jpg", "*win*.jpeg", "*win*.png"))
LOST_IMAGE_PATH = _find_asset(
    ASSET_DIR / "images",
    "Lost.jpg",
    ("*lost*.jpg", "*lost*.jpeg", "*lost*.png", "*gameover*.jpg", "*gameover*.png"),
)
WIN_SOUND_PATH = _find_asset(
    ASSET_DIR / "sounds",
    "emand_edroff-victory-bell-success-fanfare-576275.mp3",
    ("*victory-bell*.mp3", "*win*.mp3"),
)
GAMEOVER_SOUND_PATH = _find_asset(
    ASSET_DIR / "sounds",
    "koiroylers-game-over-voice-355993.mp3",
    ("*game-over*.mp3", "*gameover*.mp3"),
)


def _ensure_mixer() -> bool:
    if pygame is None:
        return False
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        return True
    except pygame.error:
        return False








def _play_sound(sound_path: Path) -> None:
    if not sound_path.exists():
        print(f"Sound file not found: {sound_path}")
        return
    if not _ensure_mixer():
        print("Audio mixer unavailable (is pygame installed?).")
        return
    try:
        pygame.mixer.music.load(str(sound_path))
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.05)
        pygame.mixer.music.unload()
    except pygame.error as exc:
        print(f"Could not play sound: {exc}")


def _open_image(image_path: Path) -> None:
    if not image_path.exists():
        print(f"Image file not found: {image_path}")
        return
    try:
        if sys.platform.startswith("darwin"):
            subprocess.Popen(["open", str(image_path)])
        elif sys.platform.startswith("win"):
            subprocess.Popen(["start", "", str(image_path)], shell=True)
        else:
            subprocess.Popen(["xdg-open", str(image_path)])
    except OSError as exc:
        print(f"Could not open image: {exc}")

def _print_match_result(player_score: int, computer_score: int, *, finished_match: bool = False) -> None:
    print(f"\nFinal score: you {player_score}, computer {computer_score}.")
    if player_score > computer_score:
        print("Player has won overall!")
        if finished_match:
            _open_image(WIN_IMAGE_PATH)
            _play_sound(WIN_SOUND_PATH)
    elif computer_score > player_score:
        print("Computer has won overall!")
        if finished_match:
            _open_image(LOST_IMAGE_PATH)
            _play_sound(GAMEOVER_SOUND_PATH)
    else:
        print("Overall match is a tie!")
    print("Thanks for playing Rock, Paper, Scissors, Well, Feather!")


def rock_paper_scissors() -> None:
    choices = ("rock", "paper", "scissors", "well", "feather")
    all_choices = (*choices, "word")
    beats = {
        "rock": {"scissors", "feather"},
        "paper": {"rock", "well"},
        "scissors": {"paper", "feather"},
        "well": {"rock", "scissors"},
        "feather": {"paper", "well"},
        "word": set(choices),
    }
    player_score = 0
    computer_score = 0

    print(f"Welcome to Rock, Paper, Scissors, Well, Feather! (First to {WIN_SCORE})")

    while True:
        player = (
            input("\nrock, paper, scissors, well, feather or quit: ")
            .strip()
            .lower()
        )

        if player == "quit":
            _print_match_result(player_score, computer_score, finished_match=False)
            break

        if player not in all_choices:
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

        if player_score >= WIN_SCORE or computer_score >= WIN_SCORE:
            _print_match_result(player_score, computer_score, finished_match=True)
            break


if __name__ == "__main__":
    rock_paper_scissors()