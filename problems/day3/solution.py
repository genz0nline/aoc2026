from collections import defaultdict
from sys import argv

test_answers = [
    *([1] * 4),
    *([2] * 4),
    5,
    30,
]

def calculate_squares(input):
    counter = 0
    for i in range(len(input)):
        for j in range(len(input)):
            if input[i][j] == "#":
                print(f"({i}, {j})")
                for w in range(1, min(len(input) - j - 1, len(input) - i - 1)):
                    if input[i][j + w] == "#" and input[i+w][j] == "#" and input[i+w][j+w] == "#":
                        print(f"({i}, {j}) + {w}")
                        counter += 1
    return counter

if __name__ == "__main__":
    if len(argv) != 2:
        print("Usage: `python solution.py --test` or `python solution.py --run`")
        exit(1)

    if argv[1] == "--test":
        for n, answer in enumerate(test_answers):
            with open(f"./test_input_{n+1}", "r") as file:
                print("======================")
                print(file.read())
                input = file.read().split("\n")
                print(f"test_{n+1}: {str(calculate_squares(input))} V {answer}")

    if argv[1] == "--run":
        with open(f"./input.txt", "r") as file:
            print("======================")
            print(file.read())
            input = file.read().split("\n")
            print(calculate_squares(input))
