from sys import argv
from collections import defaultdict

REPER_POINTS = [
    (1, (47, 30)),
    (2, (29, 59)),
    (3, (56, 35))
]

TEST_REPER_POINTS = [
    (1, (11, 20)),
    (2, (10, 22)),
    (3, (12, 20)),
]

SEARCH_ID = 2026
TEST_SEARCH_ID = 7

if __name__ == "__main__":
    if len(argv) == 2 and argv[1] == "--test":
        input_file = "./test_input.txt"
        reper_points = TEST_REPER_POINTS
        search_id = TEST_SEARCH_ID
    else:
        input_file = "./input.txt"
        reper_points = REPER_POINTS
        search_id = SEARCH_ID
    

    adjacents = defaultdict(set)
    with open(input_file, "r") as f:
        for line in f:
            line = line.split("-")
            q = int(line[0].strip())
            vs = line[1].strip()
            for v in vs.split(","):
                v = int(v)
                adjacents[q].add(v)
                adjacents[v].add(q)

    print(adjacents)

    print("Calculating distances:")
    distances = {}
    reper_ids = {1, 2, 3}
    covered = {search_id: ("v", list(adjacents[search_id])[0], (0, 0))}
    while len(distances) < 3:
        next_lvl = {}
        for k, data in covered.items():
            orientation, previous, vector = data
            for adjacent in adjacents[k]:
                if len(adjacents[previous] & adjacents[adjacent]) == 2:
                    new_orientation = "v" if orientation == "h" else "h"
                else:
                    new_orientation = orientation
                new_previous = k
                x, y = vector
                new_vector = x + (1 if new_orientation == "h" else 0), y + (1 if new_orientation == "v" else 0)
                next_lvl[adjacent] = (new_orientation, new_previous, new_vector)
        for k in covered.keys():
            if k in next_lvl:
                del next_lvl[k]
        for r in reper_ids:
            if r in next_lvl.keys():
                distances[r] = next_lvl[r][2]
        covered |= next_lvl
    print(distances)

    circles = []
    for rep_id, coords in reper_points:
        x, y = coords
        print(distances[rep_id])
        u, v = distances[rep_id]
        candidates = {
            (x + u, y + v),
            (x - u, y + v),
            (x + u, y - v),
            (x - u, y - v),
        }
        circles.append(candidates)
    print(circles)
    intersection = circles[0] & circles[1] & circles[2]
    print("Intersection: ", intersection)

    while len(adjacents) > 1:
        removed_keys = set()
        for key, value in adjacents.items():
            if len(value) < 4:
                removed_keys.add(key)
        for key in removed_keys:
             del adjacents[key]
        for key in adjacents.keys():
            adjacents[key] -= removed_keys
    print(list(adjacents.keys())[0])
            
