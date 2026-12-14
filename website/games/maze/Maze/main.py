import asyncio
import sys
from pathlib import Path

import pygame

BASE_DIR = Path(__file__).resolve().parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


async def main():
    from Maze.maze import play_mazerunner

    play_mazerunner()

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())