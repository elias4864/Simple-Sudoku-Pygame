import sys
from pathlib import Path

# Sicherstellen, dass `src/` im Suchpfad liegt, auch wenn `main.py` direkt gestartet wird.
SRC_DIR = Path(__file__).resolve().parent.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from turm_based_games.assets.towerdefensegame import TowerGame  # noqa: E402


def start_game() -> None:
    game = TowerGame.create()
    game.start_game()


if __name__ == "__main__":
    start_game()