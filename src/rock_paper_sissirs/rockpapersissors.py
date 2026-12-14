from pathlib import Path
from random import choice, choices as weighted_choices, random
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

"""Difficult Levels(Nightmare
"""
DIFFICULTIES: dict[str, dict] = {
    "nightmare": {
        "label": "Nightmare",
        "counter_weight": 3.5,        # Gewichtung für Züge, die deinen letzten Zug schlagen
        "loss_score_drop": 2,         # Punkteabzug bei eigener Niederlage (min. 0)
        "draw_player_penalty": 0,     # Strafpunkte für dich bei Unentschieden
        "shield_chance": 0.0,         # Chance, dass der Computer deinen Treffer blockt
        "jam_chance": 0.0,
        # Chance, dass dein Zug verfälscht wird
    },
    "abyss": {
        "label": "Abyss",
        "counter_weight": 5.0,
        "loss_score_drop": 2,
        "draw_player_penalty": 1,
        "shield_chance": 0.25,
        "jam_chance": 0.10,
    },
    "godmode": {
        "label": "Godmode",
        "counter_weight": 7.5,
        "loss_score_drop": 3,
        "draw_player_penalty": 1,
        "shield_chance": 0.35,
        "jam_chance": 0.22,
    },
}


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


def _print_match_result(
    player_score: int,
    computer_score: int,
    difficulty_name: str,
    *,
    finished_match: bool = False,
) -> None:
    print(f"\n[{difficulty_name}] Final score: you {player_score}, computer {computer_score}.")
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


def _choose_difficulty() -> dict:
    print("Choose a brutal difficulty level:")
    for key, attrs in DIFFICULTIES.items():
        print(
            f"  - {key} ({attrs['label']}): "
            f"counter={attrs['counter_weight']}, "
            f"loss_drop=-{attrs['loss_score_drop']}, "
            f"draw_penalty=-{attrs['draw_player_penalty']}, "
            f"shield={int(attrs['shield_chance'] * 100)}%, "
            f"jam={int(attrs['jam_chance'] * 100)}%"
        )

    while True:
        selected = input("Difficulty (nightmare, abyss, godmode): ").strip().lower()
        if selected in DIFFICULTIES:
            return DIFFICULTIES[selected]
        print("Invalid difficulty. Choose nightmare, abyss, or godmode.")

"""Method for every Computer Move
"""
def _pick_computer_move(
    valid_choices: tuple[str, ...],
    beats: dict[str, set[str]],
    last_player_move: str | None,
    counter_weight: float,
) -> str:
    if not last_player_move or last_player_move not in beats:
        return choice(valid_choices)

    # Züge bevorzugen, die den letzten Spielerzug schlagen
    weights: list[float] = []
    for move in valid_choices:
        if last_player_move in beats[move]:
            weights.append(counter_weight)
        else:
            weights.append(1.0)
    return weighted_choices(valid_choices, weights=weights, k=1)[0]


def _apply_jam_if_triggered(
    player_move: str,
    valid_choices: tuple[str, ...],
    beats: dict[str, set[str]],
    jam_chance: float,
) -> str:
    if jam_chance <= 0.0 or random() >= jam_chance:
        return player_move

    # Wählt einen Zug, der möglichst viele der Standard-Züge verliert
    weaker_moves = [m for m in valid_choices if len(beats[m]) <= 2 and m != player_move]
    if not weaker_moves:
        return player_move
    jammed = choice(weaker_moves)
    print(f"Jam! Your move '{player_move}' was corrupted into '{jammed}'.")
    return jammed


def rock_paper_scissors() -> None:
    valid_choices = ("rock", "paper", "scissors", "well", "feather")
    all_choices = (*valid_choices, "word")
    beats = {
        "rock": {"scissors", "feather"},
        "paper": {"rock", "well"},
        "scissors": {"paper", "feather"},
        "well": {"rock", "scissors"},
        "feather": {"paper", "well"},
        "word": set(valid_choices),
    }

    diff = _choose_difficulty()
    player_score = 0
    computer_score = 0
    last_player_move: str | None = None

    print(
        f"\nWelcome to {diff['label']} Rock, Paper, Scissors, Well, Feather! "
        f"(First to {WIN_SCORE})"
    )

    while True:
        raw_input = (
            input("\nrock, paper, scissors, well, feather or quit: ")
            .strip()
            .lower()
        )

        if raw_input == "quit":
            _print_match_result(
                player_score, computer_score, diff["label"], finished_match=False
            )
            break

        if raw_input not in all_choices:
            print("Invalid choice. Choose rock, paper, scissors, well, feather or quit.")
            continue

        effective_player = _apply_jam_if_triggered(
            raw_input, valid_choices, beats, diff["jam_chance"]
        )
        computer = _pick_computer_move(
            valid_choices, beats, last_player_move, diff["counter_weight"]
        )
        last_player_move = effective_player

        print(f"Computer chose {computer}.")

        if effective_player == computer:
            print("Draw.")
            if diff["draw_player_penalty"] > 0:
                player_score = max(0, player_score - diff["draw_player_penalty"])
                print(
                    f"Draw penalty! You lose {diff['draw_player_penalty']} point(s)."
                )
        elif computer in beats[effective_player]:
            if diff["shield_chance"] > 0.0 and random() < diff["shield_chance"]:
                print("Computer raised a shield! Your winning hit was blocked.")
            else:
                player_score += 1
                print("You win this round.")
        else:
            computer_score += 1
            drop = diff["loss_score_drop"]
            if drop > 0:
                player_score = max(0, player_score - drop)
                print(
                    f"Computer wins this round! Heavy attribute: you lose {drop} point(s)."
                )
            else:
                print("Computer wins this round.")

        print(f"Score -> You: {player_score} | Computer: {computer_score}")

        if player_score >= WIN_SCORE or computer_score >= WIN_SCORE:
            _print_match_result(
                player_score, computer_score, diff["label"], finished_match=True
            )

            break


if __name__ == "__main__":
    rock_paper_scissors()