from sys import argv

STARTING = 2026

def parse_instruction(instruction):
    tokens = [t.strip() for t in instruction.split()]
    tokens = tokens[2:]
    operator = (lambda acc: int(tokens[0]) - acc) if tokens[1] == "-" else \
               (lambda acc: int(tokens[2]) + acc)
    if len(tokens) > 3:
        if tokens[5] == "<":
            ifed_operator = lambda acc: operator(acc) if acc < int(tokens[6]) else acc
        else:
            ifed_operator = lambda acc: operator(acc) if acc > int(tokens[6]) else acc
        return ifed_operator
    return operator

if __name__ == "__main__":
    test = len(argv) > 1 and argv[1] == "--test"
    input_file = "./test_input.txt" if test else "./input.txt"

    with open(input_file, "r") as file:
        instructions = [instr.strip() for instr in file.readlines()]

    value = STARTING
    for instruction in instructions:
         instr = parse_instruction(instruction)
         value = instr(value)

    print(value)
        
