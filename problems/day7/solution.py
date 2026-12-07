from typing import Tuple
from sys import argv

INPUT_FILE = "./input.txt"
TEST_INPUT_FILE = "./test_input.txt"

def find_token(token, instructions) -> Tuple[int, int]:
    match (instructions[token][0]):
        case "at":
            x, y = instructions[token][1].split(",")
            result = (int(x), int(y))
        case "between":
            x1, y1 = find_token(instructions[token][1], instructions)
            x2, y2 = find_token(instructions[token][2], instructions)
            result = (x1+x2 // 2, y1 + y2 // 2)
        case _:
            u, v = instructions[token][0].split(",")
            u, v = int(u), int(v)
            x, y = find_token(instructions[token][1], instructions)
            result = (x + u, y + v)
    print(f"{token}: {result}")
    return result


if __name__ == "__main__":
    if len(argv) > 1 and argv[1] == "--test":
        input_file = TEST_INPUT_FILE
    else:
        input_file = INPUT_FILE

    instructions = {}
    with open(input_file, "r") as file:
        for line in file:
            tokens = [token for token in line.strip().split(" ") if token not in ["is", "and", "from"]]
            instructions[tokens[0]] = tokens[1:]
    for k in instructions:
        print(k, instructions[k])

    print(find_token("SHOVEL", instructions))
