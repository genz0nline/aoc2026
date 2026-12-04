from itertools import product
from collections import defaultdict
from sys import argv

test_answers = [
    *([1] * 4),
    *([6] * 2),
    5,
    196,
]

def step(coord, vect):
    i, j = coord
    u, v = vect
    return (i - v, j + u), (v, -u)

def calculate_squares(inp):
    n = len(inp)
    counter = 0
    for i in range(n):
        for j in range(n):
            if inp[i][j] == "#":
                for u, v in product(range(n), repeat=2):
                    if v == 0:
                        continue

                    coord = (i, j)
                    vect = (u, v)

                    all_trees = True
                    for k in range(3):
                        coord, vect = step(coord, vect)
                        if not (0 <= coord[0] and coord[0] < n and 0 <= coord[1] and coord[1] < n) or inp[coord[0]][coord[1]] != "#":
                            all_trees = False
                            break

                    if all_trees:
                        counter += 1
    return counter

def read_file(file):
    file = file.read()
    return [line for line in file.split("\n") if line]


if __name__ == "__main__":
    if len(argv) >= 2 and argv[1] == "--test":
        for n, answer in enumerate(test_answers):
            with open(f"./test_input_{n+1}", "r") as file:
                inp = read_file(file)
                result = calculate_squares(inp)
                print(f"test_{n+1}: {str(result)} V {answer}")
    else:
        with open(f"./input.txt", "r") as file:
            inp = read_file(file)
            result = calculate_squares(inp)
            print(f"{result}")
