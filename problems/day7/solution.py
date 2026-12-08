from collections import defaultdict
from typing import Dict, Tuple
from sys import argv

INPUT_FILE = "./input.txt"
TEST_INPUT_FILE = "./test_input.txt"


SEARCH = "X"


def resolve_between(op1: str | None, op2: str | None, op3: str | None, coords: Dict[str, Tuple[int, int]]) -> Tuple[int, int]:
    if op1 is None:
        return tuple((x + y) // 2 for x, y in zip(coords[op2], coords[op3]))
    elif op2 is None:
        return tuple(2 * x - y for x, y in zip(coords[op1], coords[op3]))
    else:
        return tuple(2 * x - y for x, y in zip(coords[op1], coords[op2]))


def resolve_shift(op1: str | None, op2: str | None, shift: Tuple[int, int], coords: Dict[str, Tuple[int, int]]) -> Tuple[int, int]:
    if op1 is None:
        return tuple(x + y for x, y in zip(coords[op2], shift))
    elif op2 is None:
        return tuple(x - y for x, y in zip(coords[op1], shift))


if __name__ == "__main__":
    if len(argv) > 1 and argv[1] == "--test":
        input_file = TEST_INPUT_FILE
    else:
        input_file = INPUT_FILE

    instructions = []
    coords = {}
    tokens_count = 0
    solved_tokens = []

    all_betweens = defaultdict(set)

    betweens_op1 = defaultdict(set)
    betweens_op2 = defaultdict(set)
    betweens_op3 = defaultdict(set)
    froms_op1 = defaultdict(set)
    froms_op2 = defaultdict(set)
    with open(input_file, "r") as file:
        for line in file:
            tokens = [token for token in line.strip().split(" ") if token not in ["is", "and", "from"]]
            match tokens[1]:
                case "at":
                    coords[tokens[0]] = None
                    instructions.append([tokens, False])
                case "between":
                    coords[tokens[0]] = None
                    coords[tokens[2]] = None
                    coords[tokens[3]] = None
                    instructions.append([tokens, False])
                    betweens_op1[frozenset([tokens[2], tokens[3]])].add(tokens[0])
                    betweens_op2[frozenset([tokens[0], tokens[3]])].add(tokens[2])
                    betweens_op3[frozenset([tokens[0], tokens[2]])].add(tokens[3])
                    all_betweens[tokens[0]].add(frozenset([tokens[2], tokens[3]]))
                case _:
                    coords[tokens[0]] = None
                    coords[tokens[2]] = None
                    froms_op1[frozenset([tokens[2], tokens[1]])].add(tokens[0])
                    froms_op2[frozenset([tokens[0], tokens[1]])].add(tokens[2])
                    instructions.append([tokens, False])
    
    for k, v in all_betweens.items():
        op1 = k
        for between in v:
            op2, op3 = between
            op4 = None
            op5 = None
            if op2 in all_betweens:
                for op2_between in all_betweens[op2]:
                    if op1 in op2_between:
                        op4 = [op for op in op2_between if op != op1][0]
            if op3 in all_betweens:
                for op3_between in all_betweens[op3]:
                    if op1 in op3_between:
                        op5 = [op for op in op3_between if op != op1][0]
            if op4 and op5:
                print(op1, op2, op3)
                print("\t", op1, op4, op5)

    betweens_op1 = {k: v for k, v in betweens_op1.items() if len(v) > 1}
    betweens_op2 = {k: v for k, v in betweens_op2.items() if len(v) > 1}
    betweens_op3 = {k: v for k, v in betweens_op3.items() if len(v) > 1}
    froms_op1 = {k: v for k, v in froms_op1.items() if len(v) > 1}
    froms_op2 = {k: v for k, v in froms_op2.items() if len(v) > 1}
    
    # print(betweens_op1)
    # print(betweens_op2)
    # print(betweens_op3)
    # print(froms_op1)
    # print(froms_op2)

    # between_buddies = defaultdict(set)
    # for v in betweens.values():
    #     if len(v) > 1:
    #         for b in v:
    #             between_buddies[b] |= v
    #
    # print(between_buddies)

    tokens_count = len(coords)

    while SEARCH not in solved_tokens:
        # print(len(solved_tokens))
        # print(betweens_op1)
        # print(betweens_op2)
        # print(betweens_op3)
        # print(froms_op1)
        # print(froms_op2)

        for betweens in (betweens_op1, betweens_op2, betweens_op3):
            found_in_betweens = set()
            for k, v in betweens.items():
                for token in v:
                    if coords[token]:
                        found_in_betweens.add(k)
                        for t2 in v:
                            if t2 != token:
                                coords[t2] = coords[token]
                                solved_tokens.append(t2)

            for k in found_in_betweens:
                del betweens[k]

        for froms in (froms_op1, froms_op2):
            found_in_froms = set()
            for k, v in froms.items():
                for token in v:
                    if coords[token]:
                        found_in_froms.add(k)
                        for t2 in v:
                            if t2 != token:
                                coords[t2] = coords[token]
                                solved_tokens.append(t2)
            for k in found_in_froms:
                del froms[k]


        # if solved_tokens:
        #     print(len(solved_tokens), solved_tokens[-1])
        # for k, v in coords.items():
        #     if k == "X":
        #         print(f"\t{k}: {v}")
        for instruction in instructions:
            tokens, solved = instruction
            if solved:
                continue

            operation = tokens[1]
            match operation:
                case "at":
                    coords[tokens[0]] = tuple(int(coord) for coord in tokens[2].split(","))
                    instruction[1] = True
                    solved_tokens.append(tokens[0])
                case "between":
                    op1 = tokens[0]
                    op2 = tokens[2]
                    op3 = tokens[3]
                    ops = [op1, op2, op3]
                    ops = len([op for op in ops if coords[op] is not None])
                    if coords[op1] and coords[op2]:
                        coords[op3] = resolve_between(op1, op2, None, coords)
                        solved_tokens.append(op3)
                        instruction[1] = True
                    elif coords[op1] and coords[op3]:
                        coords[op2] = resolve_between(op1, None, op3, coords)
                        solved_tokens.append(op2)
                        instruction[1] = True
                    elif coords[op2] and coords[op3]:
                        coords[op1] = resolve_between(None, op2, op3, coords)
                        solved_tokens.append(op1)
                        instruction[1] = True
                    else:
                        continue
                case _:
                    op1 = tokens[0]
                    op2 = tokens[2]
                    shift = tuple(int(coord) for coord in tokens[1].split(","))
                    if coords[op1]:
                        coords[op2] = resolve_shift(op1, None, shift, coords)
                        solved_tokens.append(op2)
                        instruction[1] = True
                    elif coords[op2]:
                        resolved = resolve_shift(None, op2, shift, coords)
                        coords[op1] = resolved
                        solved_tokens.append(op1)
                        instruction[1] = True
                    else:
                        continue
    print(coords[SEARCH])

