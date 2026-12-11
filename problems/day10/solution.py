import heapq
from typing import List, Tuple, Set
from enum import Enum
from copy import deepcopy
from itertools import product
from collections import deque
from sys import argv
import sys

sys.setrecursionlimit(2000)


def parse_grid(grid: List[str]) -> List[List[str]]:
    return [list(row.strip()) for row in grid]

def print_grid(grid: List[List[str]]):
    print()
    print("=" * len(grid[0]))
    for row in grid:
        for el in row:
            print(el, end="")
        print()
    print("=" * len(grid[0]))
    print()

def print_grid_with_robots(grid: List[List[str]], robots: List[List[int]]):
    print()
    print("=" * len(grid[0]))
    robots_set = {(robot[0], robot[1]) for robot in robots}
    for i in range(len(grid)):
        for j in range(len(grid[0])):
            if (i, j) in robots_set:
                print("@", end="")
            else:
                print(grid[i][j], end="")
        print()
    print("=" * len(grid[0]))
    print()

def block_check(n: Tuple[int, int], grid: List[List[str]]) -> bool:
    x, y = n
    return (grid[x][y] != "#")

class Direction(Enum):
    UP = (-1, 0)
    RIGHT = (0, 1)
    DOWN = (1, 0)
    LEFT = (0, -1)

def dir_letter(d: Direction):
    match d:
        case Direction.UP:
            return "U"
        case Direction.RIGHT:
            return "R"
        case Direction.DOWN:
            return "D"
        case Direction.LEFT:
            return "L"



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

def to_tuple(lst: List[List[int]]) -> Tuple[Tuple[int, ...], ...]:
    return tuple(tuple(l) for l in lst)

def command(
    robots: Tuple[Tuple[int, int], ...],
    d: Direction,
    grid,
) -> Tuple[Tuple[int, int], ...] | None:
    u, v = d.value
    lst = []
    for robot in robots:
        x, y = robot[0] + u, robot[1] + v
        if not block_check((x, y), grid):
            lst.append((robot[0], robot[1]))
        else:
            lst.append((x, y))
    if robots == tuple(lst):
        return None
    return tuple(lst)


def solved(robots: Tuple[Tuple[int, int], ...], grid) -> bool:
    for robot in robots:
        i, j = robot
        if grid[i][j] != "S":
            return False
    return True

def get_ripples(grid: List[List[str]]) -> List[List[str | int]]:
    N = len(grid)
    M = len(grid[0])
    ripples = [["-"] * M for i in range(N)]
    q = deque()
    cnt_hash = 0
    cnt_all = 0
    for i in range(N):
        for j in range(M):
            if grid[i][j] == "S":
                q.append(((i, j), 0))
            elif grid[i][j] == "#":
                ripples[i][j] = "#"

    while q:
        (i, j), r = q.popleft()
        if ripples[i][j] == "-":
            ripples[i][j] = r
            if i+1 < N:
                q.append(((i+1,j), r+1))
            if i-1 >= 0:
                q.append(((i-1,j), r+1))
            if j+1 < M:
                q.append(((i,j+1), r+1))
            if j-1 >= 0:
                q.append(((i,j-1), r+1))

    return ripples

def add_to_heap(
    heap: list,
    robots: Tuple[Tuple[int, int], ...],
    grid: List[List[str]],
    ripples: List[List[str | int]],
    moves: int,
    record: str,
):
    score = moves + max(
        ripples[robot[0]][robot[1]] for robot in robots
    )
    heapq.heappush(heap, (score, robots, moves, record))

def solve(
    grid: List[List[str]],
) -> int | None:
    N = len(grid)
    M = len(grid[0])

    robots_lst = []
    for i in range(N):
        for j in range(M):
            if grid[i][j] == "@":
                robots_lst.append((i,j))
                grid[i][j] = "x"
    robots = tuple(robots_lst)

    ripples = get_ripples(grid)

    min_solution = None

    heap = []
    add_to_heap(heap, robots, grid, ripples, 0, "")

    seen_state = {robots: 0}
    
    while heap:
        score, robots, moves, record = heapq.heappop(heap)

        if solved(robots, grid):
            if not min_solution or min_solution > score:
                min_solution = score
            continue

        for d in Direction:
            rs = command(robots, d, grid)
            new_record = record + dir_letter(d)

            if not rs:
                continue

            if rs in seen_state and seen_state[rs] <= moves + 1:
                continue
            seen_state[rs] = moves + 1

            if min_solution and (score >= min_solution):
                continue
            add_to_heap(heap, rs, grid, ripples, moves + 1, new_record)

    return min_solution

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
