#!/usr/bin/env python3
"""R61-T004: compile the article's own maxSumSubarray and test the stated loop
invariant after every window, on the fixture and bounded variations. Also checks
the published output, table and boundary case. Exits non-zero on failure."""
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/extra/Sliding-Window/maximum-sum-subarray-size-K.md"
EVIDENCE = pathlib.Path(__file__).resolve().parent / "evidence.txt"

FIXTURE = ([2, 1, 5, 1, 3, 2], 3)
VARIATIONS = [
    ([2, 1, 5, 1, 3, 2], 6),   # K equals the length
    ([2, 1, 5, 1, 3, 2], 1),   # smallest K
    ([7], 1),                  # smallest array
    ([-4, -2, -7], 2),         # all negative
    ([0, 0, 0, 0], 2),         # all equal
    ([9, 8, 1, 1, 1], 2),      # best window first
    ([1, 1, 1, 8, 9], 2),      # best window last
]

# Lines in the article's function after which the invariant must hold
HOOKS = {"max_sum = current_sum;\n": "k - 1",
         "max_sum = max(max_sum, current_sum);  // Update max sum\n": "i"}


def check_equal(label, actual, expected, log):
    log.append(f"[{label}]\n  expected: {expected!r}\n  actual:   {actual!r}")
    assert actual == expected, f"{label}: expected {expected!r}, got {actual!r}"


def compile_run(code, tmp, name, stdin=""):
    src, exe = pathlib.Path(tmp, name + ".cpp"), pathlib.Path(tmp, name)
    src.write_text(code)
    # check=True propagates compile and run failures
    subprocess.run(["c++", "-std=c++17", "-Wall", "-Werror", str(src), "-o", str(exe)], check=True)
    return subprocess.run([str(exe)], input=stdin, capture_output=True, text=True, check=True).stdout


def expected_states(arr, k):
    sums = [sum(arr[i:i + k]) for i in range(len(arr) - k + 1)]
    return [[j + k - 1, s, max(sums[:j + 1])] for j, s in enumerate(sums)]


def main():
    text = DOC.read_text()
    program = re.search(r"```cpp\n(.*?)```", text, re.S).group(1)
    published = re.search(r"```text\n(.*?)```", text, re.S).group(1)
    table = [[int(i), int(c), int(m)] for i, c, m in
             re.findall(r"^\| (\d+) \| `\[.*?\]` \| (-?\d+) \| (-?\d+) \|$", text, re.M)]
    log = []

    function = program.split("int main()")[0]
    for line, index in HOOKS.items():
        assert function.count(line) == 1, f"article code changed, cannot find: {line!r}"
        function = function.replace(line, line + f'printf("STATE %d %d %d\\n", {index}, current_sum, max_sum);\n')

    with tempfile.TemporaryDirectory() as tmp:
        check_equal("published program output", compile_run(program, tmp, "original"), published, log)
        check_equal("published table", table, expected_states(*FIXTURE), log)

        for n, (arr, k) in enumerate([FIXTURE] + VARIATIONS):
            code = ("#include <cstdio>\n#include <algorithm>\n" + function
                    + f"int main() {{ printf(\"RESULT %d\\n\", maxSumSubarray({{{','.join(map(str, arr))}}}, {k})); }}\n")
            lines = compile_run(code, tmp, f"case{n}").splitlines()
            states = [[int(v) for v in s.split()[1:]] for s in lines if s.startswith("STATE")]
            check_equal(f"invariant arr={arr} K={k}", states, expected_states(arr, k), log)
            check_equal(f"result arr={arr} K={k}", lines[-1], f"RESULT {expected_states(arr, k)[-1][2]}", log)

        try:
            check_equal("deliberate wrong result", lines[-1], "RESULT 0", [])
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
