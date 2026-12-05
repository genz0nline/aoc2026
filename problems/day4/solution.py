from sys import argv


def check(instr, barcode):
    for i in range(instr):
        subcode = barcode[i::instr]
        subcode_class = next(iter([c for c in subcode if c != "?"]), "?")
        if any((c != subcode_class and c != "?") for c in subcode):
            return False
    return True


def min_instructions(barcode):
    result = 1
    while not check(result, barcode):
        result += 1
    return result


tests = [
    ("rgbrgbrgbr", 3),
    ("?rv", 2),
    ("o??v???y", 5),
    ("??bg?v??", 4),
    ("??b?????", 1),
    ("???", 1),
]

def test():
    for n, test in enumerate(tests):
        result = min_instructions(test[0])
        print(f"Test {n+1}: {test[0]} - {result} {"==" if result == test[1] else "<>"} {test[1]}")

def main(input_file):
    res = 0
    with open(input_file, "r") as file:
        for line in file:
            print(line.strip())
            res += min_instructions(line.strip())
    print(res)


if __name__ == "__main__":
    if len(argv) != 2:
        print("Usage: `python solution.py --test` or `python solution.py <path_to_input_file>`")
        exit(1)
    if argv[1] == "--test":
        test()
    else:
        main(argv[1])
