from collections import defaultdict
from enum import Enum
from copy import deepcopy
from sys import argv
from typing import List, Tuple, Set

PRINT_TIMES = {
    "#": 0,
    ".": 0,
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

class Status(Enum):
    BLOCKED = 1
    WIRED = 2
    UNKNOWN = 3

class Arrow(Enum):
    LEFT = 1
    UP = 2
    RIGHT = 3
    DOWN = 4

    def __lt__(self, other):
        if self.__class__ is other.__class__:
            return self.value < other.value
        return NotImplemented
    

def print_curcuit(inp):
    N = len(inp)
    for i in range(N):
        for j in range(N):
            print(inp[i][j], end="")
        print()
    print(f"{"=" * N}")


def get_status(i, j, direction: Arrow, inp: List[List[str]]) -> Status:
    N = len(inp)

    match direction:
        case Arrow.LEFT:
            j -= 1
        case Arrow.RIGHT:
            j += 1
        case Arrow.UP:
            i -= 1
        case Arrow.DOWN:
            i += 1
    if i < 0 or i >= N or j < 0 or j >= N:
        return Status.BLOCKED

    match inp[i][j]:
        case "#":
            return Status.BLOCKED
        case ".":
            return Status.UNKNOWN
        case "|":
            if direction in [Arrow.LEFT, Arrow.RIGHT]:
                return Status.BLOCKED
            else:
                return Status.WIRED
        case "-":
            if direction in [Arrow.DOWN, Arrow.UP]:
                return Status.BLOCKED
            else:
                return Status.WIRED
        case "F":
            if direction in [Arrow.DOWN, Arrow.RIGHT]:
                return Status.BLOCKED
            else:
                return Status.WIRED
        case "7":
            if direction in [Arrow.DOWN, Arrow.LEFT]:
                return Status.BLOCKED
            else:
                return Status.WIRED
        case "L":
            if direction in [Arrow.UP, Arrow.RIGHT]:
                return Status.BLOCKED
            else:
                return Status.WIRED
        case "J":
            if direction in [Arrow.UP, Arrow.LEFT]:
                return Status.BLOCKED
            else:
                return Status.WIRED

    return Status.UNKNOWN

def get_letter(wired: Tuple[Arrow, ...]) -> str:
    match wired:
        case (Arrow.UP, Arrow.DOWN):
            return "|"
        case (Arrow.LEFT, Arrow.RIGHT):
            return "-"
        case (Arrow.RIGHT, Arrow.DOWN):
            return "F"
        case (Arrow.LEFT, Arrow.DOWN):
            return "7"
        case (Arrow.UP, Arrow.RIGHT):
            return "L"
        case (Arrow.LEFT, Arrow.UP):
            return "J"
        case _:
            return "."

def get_wbu(i, j, inp):
    statuses = {
        arrow: get_status(i, j, arrow, inp) for arrow in [
            Arrow.LEFT, Arrow.UP, Arrow.RIGHT, Arrow.DOWN
        ]
    }
    wired = [k for k, v in statuses.items() if v == Status.WIRED]
    blocked = [k for k, v in statuses.items() if v == Status.BLOCKED]
    unknown = [k for k, v in statuses.items() if v == Status.UNKNOWN]

    return wired, blocked, unknown

def iterate(inp: List[List[str]]) -> int:
    result = 0
    N = len(inp)
    for i in range(N):
        for j in range(N):
            if inp[i][j] != ".":
                continue

            wired, blocked, unknown = get_wbu(i, j, inp)
            wired.sort()
            blocked.sort()
            unknown.sort()
            if len(wired) == 2:
                inp[i][j] = get_letter(tuple(wired))
                if inp[i][j] != ".":
                    result += 1
            elif len(blocked) == 2:
                wired.extend(unknown)
                wired.sort()
                inp[i][j] = get_letter(tuple(wired))
                if inp[i][j] != ".":
                    result += 1
                
    return result

def score(inp):
    sum = 0
    N = len(inp)
    for i in range(N):
        for j in range(N):
            sum += PRINT_TIMES[inp[i][j]] * (1 + i + 1000 * j)
    return sum

def get_options(w: List[Arrow], b: List[Arrow], u: List[Arrow]) -> List[str]:
    allowed = w + u
    options = []
    for symbol in list("|-LJF7"):
        match symbol:
            case "|":
                if Arrow.UP in allowed and Arrow.DOWN in allowed:
                    options.append("|")
            case "-":
                if Arrow.RIGHT in allowed and Arrow.LEFT in allowed:
                    options.append("-")
            case "L":
                if Arrow.UP in allowed and Arrow.RIGHT in allowed:
                    options.append("L")
            case "J":
                if Arrow.UP in allowed and Arrow.LEFT in allowed:
                    options.append("J")
            case "F":
                if Arrow.DOWN in allowed and Arrow.RIGHT in allowed:
                    options.append("F")
            case "7":
                if Arrow.LEFT in allowed and Arrow.DOWN in allowed:
                    options.append("7")
    return options

def find_split(inp: List[List[str]]) -> Tuple[int, int, List[str]]:
    N = len(inp)
    min_options_count = 7

    i_, j_ = -1, -1
    options_ = []

    for i in range(N):
        for j in range(N):
            if inp[i][j] == ".":
                w, b, u = get_wbu(i, j, inp)
                options = get_options(w, b, u)
                if len(options) < min_options_count:
                    min_options_count = len(options)
                    i_, j_ = i, j
                    options_ = options
                    if min_options_count == 2:
                        return i, j, options
    return i_, j_, options_


def neighbors(i: int, j: int, inp: List[List[str]]) -> Set[Tuple[int, int]]:
    symbol = inp[i][j]
    match symbol:
        case "-":
            neighbors = {(i, j-1), (i, j), (i, j+1)}
        case "|":
            neighbors = {(i+1, j), (i, j), (i-1, j)}
        case "7":
            neighbors = {(i, j-1), (i, j), (i+1, j)}
        case "J":
            neighbors = {(i, j-1), (i, j), (i-1, j)}
        case "F":
            neighbors = {(i+1, j), (i, j), (i, j+1)}
        case "L":
            neighbors = {(i-1, j), (i, j), (i, j+1)}
        case _:
            neighbors = set()

    return {n for n in neighbors if inp[n[0]][n[1]] != "."}

def find_intersected(orbits: List[Set]) -> List[Tuple[int, int]]:
    orb_len = len(orbits)
    i = 0
    pairs = []
    while i < orb_len - 1:
        for j in range(i+1, orb_len):
            if len(orbits[i] & orbits[j]) > 0:
                pairs.append((i,j))
                i = j + 1
                break
        i += 1
    return []


def merge_orbits(orbits: List[Set]):
    intersected = find_intersected(orbits)
    if len(intersected) == 0:
        return orbits
    to_remove = set()
    for i, j in intersected:
        orbits[i] |= orbits[j]
        to_remove.add(j)
    return [o for i, o in enumerate(orbits) if i not in to_remove]

def traverse_once(prev: Tuple[int, int] | None, cur: Tuple[int, int], inp: List[List[str]]) -> Tuple[int, int]:
    match inp[cur[0]][cur[1]]:
        case "|":
            return [nxt for nxt in [(cur[0] + 1, cur[1]), (cur[0] - 1, cur[1])] if nxt != prev][0]
        case "-":
            return [nxt for nxt in [(cur[0], cur[1] + 1), (cur[0], cur[1] - 1)] if nxt != prev][0]
        case "L":
            return [nxt for nxt in [(cur[0], cur[1] + 1), (cur[0] - 1, cur[1])] if nxt != prev][0]
        case "J":
            return [nxt for nxt in [(cur[0], cur[1] - 1), (cur[0] - 1, cur[1])] if nxt != prev][0]
        case "F":
            return [nxt for nxt in [(cur[0], cur[1] + 1), (cur[0] + 1, cur[1])] if nxt != prev][0]
        case "7":
            return [nxt for nxt in [(cur[0], cur[1] - 1), (cur[0] + 1, cur[1])] if nxt != prev][0]
        case _:
            return (-1, -1)

def is_cycle(orbit: Set[Tuple[int, int]], inp: List[List[str]]):
    start = next(iter(orbit))
    visited = set()

    prev = None
    cur = start
    while True:
        visited.add(cur)
        prev, cur = cur, traverse_once(prev, cur, inp)
        if inp[cur[0]][cur[1]] == ".":
            return False
        if cur in visited:
            return True


def get_arrows(s: str) -> List[Arrow]:
    match s:
        case "|":
            return [Arrow.DOWN, Arrow.UP]
        case "-":
            return [Arrow.LEFT, Arrow.RIGHT]
        case "F":
            return [Arrow.DOWN, Arrow.RIGHT]
        case "7":
            return [Arrow.LEFT, Arrow.DOWN]
        case "J":
            return [Arrow.LEFT, Arrow.UP]
        case "L":
            return [Arrow.RIGHT, Arrow.UP]
        case _:
            return []

def check_correctness(inp):
    N = len(inp)
    for i in range(N):
        for j in range(N):
            if inp[i][j] not in "#.":
                arrows = get_arrows(inp[i][j])
                for arr in arrows:
                    if get_status(i, j, arr, inp) is Status.BLOCKED:
                        return False
    return True

def check_cycles(inp):
    N = len(inp)
    blocks_count = 0
    orbits = []
    for i in range(N):
        for j in range(N):
            if inp[i][j] == "#":
                blocks_count += 1

    orbits = set()
    for i in range(N):
        for j in range(N):
            if inp[i][j] in "#.":
                continue
            if inp[i][j] in orbits:
                continue
            cur = (i, j)
            prev = None
            cur_orbit = set()
            while True:
                cur_orbit.add(cur)
                prev, cur = cur, traverse_once(prev, cur, inp)
                if inp[cur[0]][cur[1]] == "." or (cur in orbits):
                    break
                if cur in cur_orbit:
                    if len(cur_orbit) == N * N - blocks_count:
                        return False
                    return True
            orbits |= cur_orbit
    return False

    

def check_solved(inp):
    N = len(inp)
    for i in range(N):
        for j in range(N):
            if inp[i][j] == ".":
                return False
    return True

def recur_solve(inp, depth = 1):
    print(f"Depth: {depth}")
    while iterate(inp) > 0:
        pass

    if not check_correctness(inp):
        return None

    if check_cycles(inp):
        return None

    if check_solved(inp):
        return inp

    i, j, options = find_split(inp)
    for option in options:
        inp_copy = deepcopy(inp)
        inp_copy[i][j] = option
        inp_copy = recur_solve(inp_copy, depth+1)
        if inp_copy != None:
            return inp_copy

    return None
    

def solve(inp):
    inp = recur_solve(inp)
    print_curcuit(inp)
    return score(inp)


if __name__ == "__main__":
    if len(argv) > 2 and argv[1] == "--test":
        input_file = f"./test_input_{argv[2]}.txt"
    else:
        input_file = "./input.txt"
    
    with open(input_file, "r") as file:
        inp = [list(line.strip()) for line in file.readlines()]
        print(solve(inp))
