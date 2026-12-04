#!/usr/bin/env python3
"""R61-T002: compile the article's own C++ solution and assert that it produces
every published example, including the single-element boundary case, and the
published step-by-step table. Exits non-zero on any failure."""
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/dsa-problems/easy/left-and-right-sum-differences.md"
EVIDENCE = pathlib.Path(__file__).resolve().parent / "evidence.txt"

# The article's snippet is a bare class, so only includes and main() are added.
HEADER = "#include <cstdio>\n#include <cstdlib>\n#include <vector>\nusing namespace std;\n"
MAIN = """
int main() {
    vector<int> nums;
    int x;
    while (scanf("%d", &x) == 1) nums.push_back(x);
    for (int a : Solution().leftRightDifference(nums)) printf("%d ", a);
}
"""


def ints(text):
    return [int(v) for v in text.split(",")]


def check_equal(label, actual, expected, log):
    log.append(f"[{label}]\n  expected: {expected}\n  actual:   {actual}")
    assert actual == expected, f"{label}: expected {expected}, got {actual}"


def main():
    text = DOC.read_text()
    examples = re.findall(r"Input: `nums = \[(.*?)\]`\nOutput: `\[(.*?)\]`", text)
    assert len(examples) == 3, f"expected 3 published examples, found {len(examples)}"
    code = re.search(r"```cpp\n(.*?)```", text, re.S).group(1)
    log = []

    with tempfile.TemporaryDirectory() as tmp:
        src, exe = pathlib.Path(tmp, "s.cpp"), pathlib.Path(tmp, "s")
        src.write_text(HEADER + code + MAIN)
        # check=True propagates compile and run failures
        subprocess.run(["c++", "-std=c++17", "-Wall", "-Werror", str(src), "-o", str(exe)], check=True)

        def solve(nums):
            out = subprocess.run([str(exe)], input=" ".join(map(str, nums)),
                                 capture_output=True, text=True, check=True).stdout
            return [int(v) for v in out.split()]

        for nums, expected in examples:
            check_equal(f"nums = [{nums}]", solve(ints(nums)), ints(expected), log)

        worked = ints(examples[0][0])
        rows = [[int(v) for v in r] for r in re.findall(r"^\| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$", text, re.M)]
        true_rows = [[i, n, sum(worked[:i]), sum(worked[i + 1:]), abs(sum(worked[:i]) - sum(worked[i + 1:]))]
                     for i, n in enumerate(worked)]
        check_equal("step table", rows, true_rows, log)
        check_equal("table answers match program", [r[4] for r in rows], solve(worked), log)

        try:
            check_equal("deliberate wrong result", solve([7]), [7], [])
        except AssertionError:
            log.append("[deliberate wrong result] correctly rejected")
        else:
            raise SystemExit("check does not fail on a wrong expected value")

    versions = [subprocess.run(c, capture_output=True, text=True, check=True).stdout.splitlines()[0]
                for c in (["c++", "--version"], ["node", "-v"])] + [f"Python {sys.version.split()[0]}"]
    EVIDENCE.write_text("Tool versions:\n  " + "\n  ".join(versions) + "\n\n" + "\n".join(log) + "\n\nALL CHECKS PASSED\n")
    print(EVIDENCE.read_text())


if __name__ == "__main__":
    main()
