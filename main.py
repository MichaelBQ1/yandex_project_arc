import arcade

WIDTH  = 800
HEIGHT = 600


def has_path(grid: list[list[int]], start: tuple[int, int], finish: tuple[int, int]) -> bool:
    '''Проверка пути лабиринта'''
    rows = len(grid)
    cols = len(grid[0])
    for row, col in (start, finish):
        if not (0 <= row < rows and 0 <= col < cols):
            return False
        if grid[row][col] != 0:
            return False
    stack   = [start]
    visited = {start}
    while stack:
        row, col = stack.pop()
        if (row, col) == finish:
            return True
        for nr, nc in (
            (row - 1, col),
            (row + 1, col),
            (row, col - 1),
            (row, col + 1)
        ):
            if (
                0 <= nr < rows
                and 0 <= nc < cols
                and grid[nr][nc] == 0
                and (nr, nc) not in visited
            ):
                visited.add((nr, nc))
                stack.append((nr, nc))
    return False


class Labyrinth(arcade.Window):
    def __init__(self):
        super().__init__(WIDTH, HEIGHT, "Labyrinth Game")