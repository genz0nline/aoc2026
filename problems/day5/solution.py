from functools import partial
from sys import argv

TEST_BUTTONS = "[9] [*9] [/2] [1->9] [oct] [bksp]"
TEST_ANSWER = 35332647
BUTTONS = "[*5] [6] [0->9] [/3] [1->9] [bksp] [oct] [*6] [7]"
PRESSES = 3

def _bksp(n: int) -> int:
    s = str(n)
    if len(s) == 1:
        return 0
    return int(s[:-1])

def _oct(n: int) -> int:
    o = oct(n)
    s = str(o)
    return int(s.split("o")[-1])

def _repl(n: int, fr: str, to: str) -> int:
    s = str(n)
    s = s.replace(fr, to)
    return int(s)

def _div(n: int, by: int) -> int:
    return n // by

def _mul(n: int, by: int) -> int:
    return n * by

def _app(n: int, by: str) -> int:
    return int(str(n) + by)

def get_op(button):
    if button == "bksp":
        return _bksp
    elif button == "oct":
        return _oct
    elif "->" in button:
        fr, to = button.split("->")
        return partial(_repl, fr=fr, to=to)
    elif button.startswith("/"):
        by = int(button[1:])
        return partial(_div, by=by)
    elif button.startswith("*"):
        by = int(button[1:])
        return partial(_mul, by=by)
    else:
        return partial(_app, by=button)

def get_ops(buttons):
    buttons = [b.strip("[] ") for b in buttons.split(" ")]
    return {get_op(button) for button in buttons}

def iterate(nums, ops):
    return {new for num in nums for op in ops if len(str((new := op(num)))) <= 4}

def solve(buttons, presses):
    ops = get_ops(buttons)
    old = set()
    new = {0}
    while len(new) > 0:
        print(len(old))
        old, new = old | new, iterate(new, ops) - old

    total = old | new
    return sum(total)


if __name__ == "__main__":
    if len(argv) > 1 and argv[1] == "--test":
        answer = solve(TEST_BUTTONS, PRESSES)
        assert answer == TEST_ANSWER, f"{answer} <> {TEST_ANSWER}"
    else:
        print(solve(BUTTONS, PRESSES))
