from typing import List, Tuple
from enum import Enum
from copy import deepcopy
from itertools import product
from sys import argv

def print_grid(grid: List[List[str]]):
    print()
    print("=" * len(grid[0]))
    for row in grid:
        for el in row:
            print(el, end="")
        print()
    print("=" * len(grid[0]))
    print()

def bound_check(n: Tuple[int, int], N: int, M: int) -> bool:
    x, y = n
    return 0 <= x and x < N and 0 <= y and y < M

def block_check(n: Tuple[int, int], grid: List[List[str]]) -> bool:
    x, y = n
    return (grid[x][y] != "#") and (grid[x][y] not in "@><v^")

class Direction(Enum):
    UP = (-1, 0)
    RIGHT = (0, 1)
    DOWN = (1, 0)
    LEFT = (0, -1)

def neg(d: Direction) -> Direction:
    match d:
        case Direction.UP:
            return Direction.DOWN
        case Direction.RIGHT:
            return Direction.LEFT
        case Direction.DOWN:
            return Direction.UP
        case Direction.LEFT:
            return Direction.RIGHT


def shift(coord: Tuple[int, int], d: Direction, times: int = 1) -> Tuple[int, int]:
    x, y = coord
    u, v = d.value
    return x + u * times, y + v * times


def step(grid, robot, d: Direction, N, M, step_ceil = None) -> int:
    nd = neg(d)
    result = 0
    while True:
        robot = shift(robot, d)
        if block_check(robot, grid) and bound_check(robot, N, M):
            result += 1
            if step_ceil and result >= step_ceil:
                return step_ceil
        else:
            return result
        if scan(robot, grid, M, M, [d, nd], 1):
            return result


def scan(robot, grid, N, M, exclude = None, step_ceil = None):
    exclude = exclude or []
    result = []
    
    ways = [(d, n) for d in Direction if d not in exclude and (n := step(grid, robot, d, N, M, step_ceil)) > 0]
    return ways


def dir_to_symbol(d: Direction) -> str:
    match d:
        case Direction.UP:
            return "^"
        case Direction.DOWN:
            return "v"
        case Direction.LEFT:
            return "<"
        case Direction.RIGHT:
            return ">"

def symbol_to_dir(s: str) -> Direction | None:
    match s:
        case "^":
            return Direction.UP
        case "v":
            return Direction.DOWN
        case ">":
            return Direction.RIGHT
        case "<":
            return Direction.LEFT
        case _:
            return None

def solve(grid, N = None, M = None, moves = 0) -> int | None:
    N = N or len(grid)
    M = M or len(grid[0])
    for i in range(N):
        for j in range(M):
            if grid[i][j] in "@><v^":
                prev_dir = symbol_to_dir(grid[i][j])
                if prev_dir:
                    exclude = [neg(prev_dir)]
                else:
                    exclude = None
                ways = scan((i, j), grid, N, M, exclude)
                if len(ways) == 0:
                    return None
                for way in ways:
                    d, n = way
                    robot = shift((i,j), d, n)
                    if grid[robot[0]][robot[1]] == "S":
                        grid[i][j] = "."
                        grid[robot[0]][robot[1]] = "#"
                        moves += n
                        result = solve(grid, N, M, moves)
                        if not result:
                            return None
                        return result
                if len(ways) == 1:
                    d, n = ways[0]
                    robot = shift((i, j), d, n)
                    grid[i][j] = "."
                    grid[robot[0]][robot[1]] = dir_to_symbol(d)
                    moves += n
                    result = solve(grid, N, M, moves)
                    if result is None:
                        dead_end = shift((i, j), d, 1)
                        grid[dead_end[0]][dead_end[1]] = "#"
                        return None
                    else:
                        return result
                min_solution = None
                for way in ways:
                    grid_copy = deepcopy(grid)
                    d, n = way
                    robot = shift((i, j), d, n)
                    grid_copy[i][j] = "."
                    target = grid_copy[robot[0]][robot[1]]
                    if target == "S":
                        grid_copy[robot[0]][robot[1]] = "#"
                    else:
                        grid_copy[robot[0]][robot[1]] = dir_to_symbol(d) 
                    moves_copy = moves + n
                    result = solve(grid_copy, N, M, moves_copy)
                    if result is None:
                        dead_end = shift((i, j), d, 1)
                        grid[dead_end[0]][dead_end[1]] = "#"
                    else:
                        if min_solution is None or result < min_solution:
                            min_solution = result
                return min_solution
    return moves



def parse_grid(grid: List[str]) -> List[List[str]]:
    return [list(row.strip()) for row in grid]


if __name__ == "__main__":
    test = len(argv) > 1 and argv[1] == "--test"

    if test:
        input_file = "./test_input.txt"
    else:
        input_file = "./input.txt"

    with open(input_file, "r") as file:
        grids = [grid.strip() for grid in file.read().split("\n\n")]
        grids = [parse_grid(grid.split("\n")) for grid in grids]

    mul = 1
    for grid in grids:
        solution = solve(grid)
        print(solution)
        mul *= solution
    print(mul)
