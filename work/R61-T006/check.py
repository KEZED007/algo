#!/usr/bin/env python3
"""R61-T006: run the article's own memoized Fibonacci and assert the published
output, the table, and the claims about call count and recursion depth.
Exits non-zero on failure."""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/extra/Recursion-depths/performance-consideration.md"
EVIDENCE = pathlib.Path(__file__).resolve().parent / "evidence.txt"


def run(code):
    # check=True propagates a crash in the article's code
    return subprocess.run([sys.executable, "-I", "-c", code], capture_output=True,
                          text=True, check=True, timeout=20).stdout


def check_equal(label, actual, expected, log):
    log.append(f"[{label}]\n  expected: {expected!r}\n  actual:   {actual!r}")
    assert actual == expected, f"{label}: expected {expected!r}, got {actual!r}"


def loop_fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def plain_calls(n):
    return 1 if n <= 1 else 1 + plain_calls(n - 1) + plain_calls(n - 2)


def main():
    text = DOC.read_text()
    program = re.search(r"```python\n(.*?)```", text, re.S).group(1)
    published = re.search(r"```text\n(.*?)```", text, re.S).group(1)
    log = []
    check_equal("published output", run(program), published, log)

    namespace = {}
    exec(program.split("\nrun(5)")[0], namespace)
    for n in range(0, 31):
        memo, stats = {}, {"calls": 0, "max_depth": 0}
        result = namespace["fib"](n, memo, stats)
        check_equal(f"n={n} result and depth", (result, stats["max_depth"]), (loop_fib(n), max(n, 1)), log)
        if n == 5:
            stored = [(int(k), int(v)) for k, v in re.findall(r"`memo\[(\d+)\] = (\d+)`", text)]
            check_equal("published table, in storing order", stored, list(memo.items()), log)
            check_equal("calls with memo and without", (stats["calls"], plain_calls(5)), (9, 15), log)

    deep = program.split("\nrun(5)")[0] + """
try:
    run(5000)
except RecursionError:
    print("RecursionError")
"""
    check_equal("memo does not prevent deep recursion", run(deep), "RecursionError\n", log)

    try:
        check_equal("deliberate wrong result", run(program), published.replace("result=5", "result=8"), [])
    except AssertionError:
        log.append("[deliberate wrong result] correctly rejected")
    else:
        raise SystemExit("check does not fail on a wrong expected value")

    node = subprocess.run(["node", "-v"], capture_output=True, text=True, check=True).stdout.strip()
    EVIDENCE.write_text(f"Tool versions:\n  Python {sys.version.split()[0]}\n  node {node}\n\n"
                        + "\n".join(log) + "\n\nALL CHECKS PASSED\n")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
