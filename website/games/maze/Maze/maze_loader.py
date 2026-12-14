from pathlib import Path

import pygame

GRID, OFFSET, THICK = 40, 10, 10

def _runs(flags):
    """Yield (start, length) for each run of consecutive True values."""
    start = None
    for k, filled in enumerate([*flags, False]):
        if filled and start is None:
            start =k
        elif not filled and start is not None:
            yield start, k - start
            start = None

def load_walls(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    h_lines, v_lines = lines[0::2], lines[1::2]
    walls = []

    #Horizontal lines
    for j, line in enumerate(h_lines):
        flags = [line[3 * i + 1: 3 * i +3]== "--" for i in range(len(line) // 3)]
        for start, n in _runs(flags):
            walls.append(pygame.Rect(OFFSET + start * GRID, OFFSET + j * GRID, n * GRID + THICK, THICK))
    #Vertical lines
    n_cols = max((len(line) for line in lines), default=0) //3 + 1
    for i in range(n_cols):
        flags = [line[3 * i : 3 * i + 1] == "|" for line in v_lines]
        for start, n in _runs(flags):
            walls.append(pygame.Rect(OFFSET + i * GRID, OFFSET + start * GRID, THICK, n * GRID + THICK))

    return walls
# Loader for Player , Hunter and Speed up
def load_entities(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
# Wie viele es gibt
    entities = {
        "player": None,
        "hunter": None,
        "speedups": [],
        "goal": None
    }

    for y, line in enumerate(lines):
        if y % 2 == 0:
            continue

        n_cols = len(line) // 3
# Definierung pro Zelle
        for col in range(n_cols):
            cell = line[3 * col:3 * col + 3]

            pos = pygame.Vector2(
                OFFSET + col * GRID + GRID / 2,
                OFFSET + (y // 2) * GRID + GRID / 2
            )

            # Player = @
            if "@" in cell:
                entities["player"] = pos

            # Hunter = #
            elif "#" in cell:
                entities["hunter"] = pos

            # Speedup = S
            elif "S" in cell:
                entities["speedups"].append(pos)

            # Goal = G
            elif "G" in cell:
                entities["goal"] = pos

    # Überprüfen, ob Player, Hunter und Goal existieren
    if entities["player"] is None:
        raise ValueError("Kein Player (@) gefunden!")

    if entities["hunter"] is None:
        raise ValueError("Kein Hunter (#) gefunden!")

    if entities["goal"] is None:
        raise ValueError("Kein Goal (G) gefunden!")

    return entities
