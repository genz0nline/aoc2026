from sys import argv
from collections import defaultdict
from enum import Enum
from typing import Dict, Tuple, List
from sys import argv

INPUT_FILE = "./input.txt"
TEST_INPUT_FILE = "./test_input.txt"

test = bool(len(argv) == 2 and argv[1] == "--test")

SEARCH = "X"

class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):
        if isinstance(other, Vector):
            return Vector(self.x + other.x, self.y + other.y)
        if isinstance(other, tuple) and len(other) == 2:
            return Vector(self.x + other[0], self.y + other[1])
        return NotImplemented

    def __radd__(self, other):
        return self.__add__(other)

    def __mul__(self, other):
        if isinstance(other, int):
            return Vector(self.x * other, self.y * other)
        return NotImplemented

    def __rmul__(self, other):
        return self.__mul__(other)

    def __neg__(self):
        return Vector(-self.x, -self.y)

    def __str__(self):
        return f"({self.x}, {self.y})"

    def __repr__(self):
        return f"Vector({self.x}, {self.y})"

def GCD(a: int, b: int) -> int:
    if a < 0:
        a = -a
    if b < 0:
        b = -b

    if a < b:
        return GCD(b, a)
    elif b == 0 or b == a:
        return a
    else:
        return GCD(b, a % b)

def swap_rows(left, rights, i, j):
    if i == j:
        return

    left[j], left[i] = left[i], left[j]
    for right in rights:
        right[j], right[i] = right[i], right[j]

def swap_columns(left, i, j, vs, varmap):
    if i == j:
        return
    for l in left:
        l[i], l[j] = l[j], l[i]
    vs[i], vs[j] = vs[j], vs[i]
    varmap[vs[i]] = i
    varmap[vs[j]] = j

def triangle(
    left: List[List[int]],
    rights: List[List[int]],
    N: int,
    M: int,
    vs: List[str],
    varmap: Dict[str, int],
    step = 0,
):
    if step >= N:
        return

    idxs = None
    found = False
    for j in range(step, M):
        for i in range(step, N):
            if left[i][j] != 0:
                idxs = (i, j)
                found = True
                break
        if found:
            break
    if idxs is None:
        return

    i, j = idxs
    swap_rows(left, rights, step, i)
    swap_columns(left, step, j, vs, varmap)

    for i in range(step+1, N):
        if left[i][step] != 0:
            gcd = GCD(left[step][step], left[i][step])
            step_multiplier = left[i][step] // gcd
            i_multiplier = left[step][step] // gcd

            left[i] = [li * i_multiplier - ls * step_multiplier for li, ls in zip(left[i], left[step])]
            for right in rights:
                right[i] = right[i] * i_multiplier - right[step] * step_multiplier

    if test:
        for i in range(N):
            for j in range(M):
                print(left[i][j], end=" ")
            print(" | ", end=" ")
            for right in rights:
                print(right[i], end=" ")
            print()
        print("------------------------")

    triangle(
        left,
        rights,
        N,
        M,
        vs,
        varmap,
        step + 1,
    )

def diagonalize(
    left: List[List[int]],
    rights: List[List[int]],
    N: int,
    M: int,
    vs: List[str],
    varmap: Dict[str, int],
    step = 0,
):
    print(f"Step {step}")
    if step >= min(N, M):
        return

    step_idx = N - step - 1
    for i in range(step_idx):
        diag = left[step_idx][step_idx]
        el = left[i][step_idx]
        gcd = GCD(diag, el)
        step_multiplier = el // gcd
        i_multiplier = diag // gcd

        left[i] = [li * i_multiplier - ls * step_multiplier for li, ls in zip(left[i], left[step_idx])]
        for right in rights:
            right[i] = right[i] * i_multiplier - right[step_idx] * step_multiplier

    diagonalize(
        left,
        rights,
        N,
        M,
        vs,
        varmap,
        step + 1,
    )


def solve(
    left: List[List[int]],
    rights: List[List[int]],
    vs: List[str],
    varmap: Dict[str, int],
    sf: str,
    N: int,
    M: int,
) -> Vector:

    triangle(
        left,
        rights,
        N,
        M,
        vs,
        varmap,
    )

    diagonalize(
        left,
        rights,
        N,
        M,
        vs,
        varmap
    )

    for n, l in enumerate(left):
        if l[varmap[sf]] != 0:
            c = [c for c in l if c != 0][0]
            coords = tuple([r[n]/c for r in rights])
            print(f"{int(coords[0])},{int(coords[1])}")
    
    return Vector(0,0)


left = [
    [1, 1, -1, 0, 1, 0],
    [2, 3, -1, -1, 2, 1],
    [-1, 0, 3, 0, -2, 1],
    [0, -1, 1, 4, -1, -2],
    [1, 1, -2, 0, 4, 0],
    [-1, 0, 2, -2, -1, 4],
]

rights = [[4, 4, -6, 13, 5, -17]]


vs = list("ABCDEF")
varmap = {v: n for n, v in enumerate(vs)}
if test:
    solve(
        left,
        rights,
        vs,
        varmap,
        "A",
        6,
        6,
    )



def parse_coords(operand: str) -> Vector:
    coords = [int(c) for c in operand.split(",")]
    return Vector(coords[0], coords[1])

if __name__ == "__main__":
    if len(argv) > 1 and argv[1] == "--test":
        input_file = TEST_INPUT_FILE
    else:
        input_file = INPUT_FILE

    instructions = []
    coords = {}
    variables = set()

    with open(input_file, "r") as file:
        for line in file:
            tokens = [token for token in line.strip().split(" ") if token not in ["is", "and"]]
            instructions.append(tokens)
            variables |= {t for t in tokens if t not in ["at", "between", "from"] and "," not in t}

        variables = list(variables)
        M = len(variables)

        variables_mapping = {}
        for i in range(len(variables)):
            variables_mapping[variables[i]] = i

        left_parts = []
        right_parts_x = []
        right_parts_y = []
        for instruction in instructions:
            if "between" in instruction:
                left, right, middle = instruction[2], instruction[3], instruction[0]
                left_part = [0] * M
                left_idx, right_idx, middle_idx = variables_mapping[left], variables_mapping[right], variables_mapping[middle]
                left_part[left_idx] = -1
                left_part[right_idx] = -1
                left_part[middle_idx] = 2
                left_parts.append(left_part)
                right_parts_x.append(0)
                right_parts_y.append(0)
            elif "at" in instruction:
                left_part = [0] * M
                variable = instruction[0]
                right_part = parse_coords(instruction[2])
                left_part[variables_mapping[variable]] = 1
                left_parts.append(left_part)
                right_parts_x.append(right_part.x)
                right_parts_y.append(right_part.y)
            elif "from" in instruction:
                left_part = [0] * M
                left_operand = instruction[0]
                right_part = parse_coords(instruction[1])
                right_operand = instruction[3]
                left_part[variables_mapping[left_operand]] = 1
                left_part[variables_mapping[right_operand]] = -1
                left_parts.append(left_part)
                right_parts_x.append(right_part.x)
                right_parts_y.append(right_part.y)
            else:
                print(instruction)

        N = len(left_parts)
        if not test:
            solve(
                left_parts,
                rights=[right_parts_x, right_parts_y],
                vs = variables,
                varmap = variables_mapping,
                sf = SEARCH,
                N = N,
                M = M
            )




#     prev_len = len(instructions) + 1
#     len_instructions = len(instructions)
#     eq_pairs = set()
#
#     # groups = [instruction.participants() for instruction in instructions]
#     # groups_len = len(groups)
#     # prev_groups_len = groups_len + 1
#     # while prev_groups_len > groups_len:
#     #     to_unite = []
#     #     for i in range(groups_len):
#     #         found_index = -1
#     #         for j in range(i+1, groups_len):
#     #             if len(groups[i] & groups[j]) > 0:
#     #                 to_unite.append((groups[i], groups[j]))
#     #                 found_index = j
#     #                 break
#     #         if found_index != -1:
#     #             break
#     #
#     #     for g1, g2 in to_unite:
#     #         g1 |= g2
#     #         try:
#     #             groups.remove(g2)
#     #         except ValueError:
#     #             print(groups)
#     #             print(g1, g2)
#     #             raise
#     #
#     #     print(len(groups))
#     #     prev_groups_len = groups_len
#     #     groups_len = len(groups)
#
#
#
#     while SEARCH not in coords:
#
#         # Adding matching betweens
#         for between_1 in instructions:
#             if not isinstance(between_1, BetweenInstruction):
#                 continue
#             for between_2 in instructions:
#                 if between_2 is between_1 or not isinstance(between_2, BetweenInstruction):
#                     continue
#                 equal_instruction = between_1.merge(between_2, coords)
#                 if equal_instruction and equal_instruction.tuple() not in eq_pairs:
#                     instructions.append(equal_instruction)
#                     eq_pairs.add(equal_instruction.tuple())
#
#         prev_len = len_instructions
#         resolved_instructions = []
#         for instruction in instructions:
#             result = instruction.resolve(coords)
#             if result:
#                 resolved_instructions.append(instruction)
#         for resolved_instruction in resolved_instructions:
#             instructions.remove(resolved_instruction)
#         len_instructions = len(instructions)
#
#         print(len(eq_pairs))
#         print(len_instructions)
#         print(f"\tAt:      {len([instr for instr in instructions if isinstance(instr, AtInstruction)])}")
#         print(f"\tBetween: {len([instr for instr in instructions if isinstance(instr, BetweenInstruction)])}")
#         print(f"\tFrom:    {len([instr for instr in instructions if isinstance(instr, FromInstruction)])}")
#         print(f"\tEquals   {len([instr for instr in instructions if isinstance(instr, EqualInstruction)])}")
#
#         for eq_instr in instructions:
#             if isinstance(eq_instr, EqualInstruction):
#                 for between_instr in instructions:
#                     if isinstance(between_instr, BetweenInstruction):
#                         if between_instr.left == eq_instr.left and between_instr.right == eq_instr.right \
#                                 or between_instr.right == eq_instr.left and between_instr.left == eq_instr.right:
#                                     print("I am heeeere!")
#
#
#     print(coords[SEARCH])
