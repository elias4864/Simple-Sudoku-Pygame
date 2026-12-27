
import asyncio
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


async def main():
    from maze_module.maze import play_mazerunner

    await play_mazerunner()


asyncio.run(main())
