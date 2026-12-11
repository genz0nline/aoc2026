import inspect
from math import inf, ceil, floor
from typing import List, Set, Tuple
from sys import argv

SEARCH = 2026


class Interval:
    def __init__(self, lower: int | float, upper: int | float):
        self.lower = lower
        self.upper = upper

    def contains(self, x: int) -> bool:
        return self.lower <= x and x <= self.upper

    def __str__(self):
        return f"{'(' if self.lower == -inf else '['}{self.lower}, {self.upper}{')' if self.upper == inf else ']'}"

    def __and__(self, other):
        if other is None:
            return None

        if isinstance(other, Interval):
            if self.upper < other.lower or other.upper < self.lower:
                return None
            return Interval(max(self.lower, other.lower), min(self.upper, other.upper))
        else:
            raise NotImplementedError({"other": type(other)})

    @property
    def copmlementary(self):
        complementary = []
        if self.lower != -inf:
            complementary.append(Interval(-inf, self.lower - 1))
        complementary.append(self)
        if self.upper != inf:
            complementary.append(Interval(self.upper + 1, inf))
        return complementary

        
class Linear:
    def __init__(self, a, b):
        self.a = a
        self.b = b

    def calculate(self, x):
        return self.a * x + self.b

    def reverse(self, y):
        x = (y - self.b ) / self.a
        if x.is_integer():
            return int(x)
        else:
            return x

    def compose(self, other: Linear):
        return Linear(self.a * other.a, self.a * other.b + self.b)

    def interval_image(self, interval: Interval):
        boundary_1 = interval.lower * self.a + self.b
        boundary_2 = interval.upper * self.a + self.b
        return Interval(min(boundary_1, boundary_2), max(boundary_1, boundary_2))

    def interval_preimage(self, interval: Interval):
        boundary_1 = (interval.lower - self.b) / self.a
        boundary_2 = (interval.upper - self.b) / self.a
        left, right = min(boundary_1, boundary_2), max(boundary_1, boundary_2)
        left = left if left in [-inf, inf] else ceil(left)
        right = right if right in [-inf, inf] else floor(right)

        if left > right:
            return None

        return Interval(left, right)

class PiecewiseLinear:
    def __init__(self, intervals: List[Interval], linears: List[Linear]):
        self.intervals = intervals
        self.linears = linears

    def print(self):
        print("_" * 100)
        for i, l in zip(self.intervals, self.linears):
            print(f"{l.a} * x + {l.b}, if x in [{i.lower}, {i.upper}]")
        print("-" * 100)

    def preimage(self, y: int) -> List[int]:
        preimages = []
        for i, l in zip(self.intervals, self.linears):
            x = l.reverse(y)
            if isinstance(x, int) and i.contains(x):
                preimages.append(x)
        return preimages

    def calculate(self, x: int):
        for i, l in zip(self.intervals, self.linears):
            if i.contains(x):
                return l.calculate(x)

    def compose(self, other: PiecewiseLinear) -> PiecewiseLinear:
        intervals = []
        linears = []
        for ext_interval, ext_linear in zip(self.intervals, self.linears):
            for int_interval, int_linear in zip(other.intervals, other.linears):
                interval = int_interval & int_linear.interval_preimage(ext_interval)
                if interval:
                    linear = ext_linear.compose(int_linear)
                    intervals.append(interval)
                    linears.append(linear)
        return PiecewiseLinear(intervals, linears)

    def map_intervals(self, intervals: List[Tuple[Interval, int]], verbose: bool = False) -> List[Tuple[Interval, int]]:
        new_intervals = []
        all_intervals = []
        for ext_interval, ext_linear in zip(self.intervals, self.linears):
            for interval, count in intervals:
                intersection = interval & ext_interval
                if intersection:
                    new = ext_linear.interval_image(intersection)
                    new_intervals.append((new, count))
                    all_intervals.extend(new.copmlementary)

        new_intervals.sort(key = lambda interval: interval[0].lower)

        lefts = set()
        rights = set()
        for interval in all_intervals:
            lefts.add(interval.lower)
            rights.add(interval.upper)

        lefts = sorted(list(lefts))
        rights = sorted(list(rights))

    
        all_intervals_sorted = [Interval(left, right) for left, right in zip(lefts, rights)]
        all_intervals_with_counts = []
        for interval in all_intervals_sorted:
            counter = 0
            for i, c in new_intervals:
                if interval & i:
                    counter += c
            all_intervals_with_counts.append((interval, counter))

        return all_intervals_with_counts


class Instruction:
    def __init__(
        self,
        instruction: str
    ):
        tokens = instruction.split()
        self.operation = tokens[3].strip()
        self.static_op = int(tokens[2] if self.operation == "-" else tokens[4])
        self.condition = None if len(tokens) < 9 else tokens[7]
        self.condition_op = None if len(tokens) < 9 else int(tokens[8])
        self.predicate = None if len(tokens) < 9 else \
                ((lambda x, t8 = tokens[8]: bool(x < int(t8))) if tokens[7] == "<" else \
                (lambda x, t8 = tokens[8]: bool(x > int(t8))))

    @property
    def intervals(self) -> List[Interval]:
        if not self.condition:
            return [Interval(-inf, inf)]

        if self.condition == "<":
            return [
                Interval(-inf, self.condition_op - 1),
                Interval(self.condition_op, inf),
            ]

        return [
            Interval(-inf, self.condition_op),
            Interval(self.condition_op + 1, inf),
        ]

    @property
    def linears(self) -> List[Linear]:
        main_linear = Linear(-1, self.static_op) if self.operation == "-" else \
                      Linear(1, self.static_op)

        if not self.condition:
            return [main_linear]

        secondary_linear = Linear(1, 0)
        if self.condition == "<":
            return [main_linear, secondary_linear]

        return [secondary_linear, main_linear]

    def _perform_operation(self, val: int) -> int:
        if self.operation == "+":
            return self.static_op + val
        elif self.operation == "-":
            return self.static_op - val
        else:
            raise NotImplementedError({"operation": self.operation})

    def _perform_reverse(self, val: int) -> Set[int]:
        pre_val = val - self.static_op
        if self.operation == "-":
            pre_val = -pre_val
        
        if not self.predicate:
            return {pre_val}

        result = set()
        if self.predicate(pre_val):
            result.add(pre_val)
        if not self.predicate(val):
            result.add(val)

        return result
        

    def perform_reverse(self, values: Set[int]) -> Set[int]:
        result = set()
        for value in values:
            result |= self._perform_reverse(value)

        return result

    def perform(self, val: int) -> int:
        if not self.predicate:
            return self._perform_operation(val)

        if self.predicate(val):
            return self._perform_operation(val)
        else:
            return val


if __name__ == "__main__":
    test = len(argv) > 1 and argv[1] == "--test"
    input_file = "./test_input.txt" if test else "./input.txt"

    with open(input_file, "r") as file:
        instructions = [instr.strip() for instr in file.readlines()]

    instructions = [Instruction(instr) for instr in instructions]

    value = SEARCH
    for instr in instructions:
         value = instr.perform(value)
    print(f"P1: {value}")

    n = len(instructions)

    intervals = [(Interval(-inf, inf), 1)]
    for n, instr in enumerate(instructions):
        pcl = PiecewiseLinear(instr.intervals, instr.linears)
        intervals = pcl.map_intervals(intervals, True if n == 0 else False)
        print(f"Step {n+1}")
        for interval, score in intervals:
            print(f"\t{interval!s}: {score}")


    for interval, count in intervals:
        if interval.contains(SEARCH):
            print(count)
