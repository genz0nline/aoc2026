from sys import argv
from collections import defaultdict

TOP_DEPTH = 3

def main():
    if len(argv) != 2:
        print("Error: use input file name as an arguement")
        exit(1)

    file_path = f"./{argv[1]}"

    counter = defaultdict(int)

    with open(file_path, 'r') as file:
        for line in file:
            num = int(line)
            counter[num] += 1

    top = sorted(counter.items(), key = lambda pair: pair[1], reverse=True)
    highest = 1
    for i in range(TOP_DEPTH):
        highest *= top[i][0]

    lowest = 1
    for i in range(-1, -1 - TOP_DEPTH, -1):
        lowest *= top[i][0]

    print(f"First half answer:      {highest}")
    print(f"Second half answer:     {lowest}")

if __name__ == "__main__":
    main()
