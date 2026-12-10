from math import ceil, sqrt
from dataclasses import dataclass
from sys import argv

@dataclass()
class Input:
    seed: str
    start: int
    length: int

START_VALUE_ADDER = 100_000_000_000_000

TEST_INP = Input(seed="abcde", start=60 + START_VALUE_ADDER, length=8)
INP = Input(seed="mjncshkq", start=1405 + START_VALUE_ADDER, length=16)

def resolve_step(k: int, s: int):
    bot, top = 0, ceil(sqrt(2 * k))
    while bot < top:
        middle = (bot + top) // 2
        if 2 * s + middle * middle - middle > 2 * k:
            top = middle - 1
        elif 2 * k >= 2 * s + middle * middle + middle:
            bot = middle + 1
        else:
            return middle
    return bot


def resolve_index(k: int, s):
    n = resolve_step(k, s)
    if k < s:
        return k
    cur_step_idx = k - (s + (n * (n - 1)) // 2)
    return 2 * n - 2 - cur_step_idx


if __name__ == "__main__":
    test = len(argv) > 1 and argv[1] == "--test"
    inp = TEST_INP if test else INP

    s = len(inp.seed)

    idx = 59
    print(idx)
    while idx >= s:
        idx = resolve_index(idx, s)
        print(idx)
    
    idxs = [i + inp.start - 1 for i in range(inp.length)]
    print(idxs)
    while not all(i < s for i in idxs):
        idxs = [resolve_index(idx, s) for idx in idxs]

    print("".join(inp.seed[idx] for idx in idxs))
    
