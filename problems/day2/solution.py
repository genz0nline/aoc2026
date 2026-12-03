from collections import Counter

test_1 = ["obbvb", 16]
test_2 = ["roygbv", 11]
test_3 = ["vbgyor", 30]
test_4 = ["vvvvvv", 35]

PATTERN = "roygbv"

tests = [
    test_1,
    test_2,
    test_3,
    test_4,
]

MAXIMIZE_DISTANCE_ORDER = "rvbgyo"

letter_mapping = {letter: index for index, letter in enumerate("roygbv")}

def map_program(program):
    return [letter_mapping[letter] for letter in program]
 
def step_diff(a, b):
    return (b - a) % 6 or 6

def calculate_distance(program):
    current_pos = 0
    for step in map_program(program):
        current_pos += step_diff(current_pos, step)

    return current_pos

def calculate_max_distance(program):
    counter = Counter(program)
    new_program = [[letter] * counter[letter] for letter in MAXIMIZE_DISTANCE_ORDER]
    new_program = [l for subprogram in new_program for l in subprogram]
    return calculate_distance(new_program)

if __name__ == "__main__":
    # for num, test in enumerate(tests):
    #     calculated = calculate_distance(test[0])
    #     print(f"Test {num}: {calculated} {'==' if calculated == test[1] else '<>'} {test[1]}")

    with open("./input.txt", "r") as file:
        print(calculate_max_distance(file.read().strip()))
