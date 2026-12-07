#!/usr/bin/env python3
"""R61-T005: run the article's own Round Robin code and assert the published
output, the boundary case, repeatability without typed input, and the same
results as the original interactive program. Exits non-zero on failure."""
import pathlib
import random
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PATH = "docs/extra/cpu-scheduling-algorithms/round-robin.md"
ORIGINAL_COMMIT = "32cdf412e53aa5de6fa2a49baf3e92e70c501d91"  # pinned in issue #5
EVIDENCE = pathlib.Path(__file__).resolve().parent / "evidence.txt"


def blocks(text, lang):
    return re.findall(rf"```{lang}\n(.*?)```", text, re.S)


def run(code, stdin=""):
    # check=True propagates a crash; the timeout stops an endless loop
    return subprocess.run([sys.executable, "-I", "-c", code], input=stdin, capture_output=True,
                          text=True, check=True, timeout=20).stdout


def from_gantt(output):
    return output[output.index("Gantt Chart:"):].rstrip()


def check_equal(label, actual, expected, log):
    log.append(f"[{label}]\n  expected: {expected!r}\n  actual:   {actual!r}")
    assert actual == expected, f"{label}: expected {expected!r}, got {actual!r}"


def main():
    text = (ROOT / PATH).read_text()
    program, boundary_call = blocks(text, "python")
    published_input, published_output, boundary_output = blocks(text, "text")
    definition, fixture_call = program.split("\nFIXTURE = ")
    log = []

    assert "input(" not in program, "the example still reads typed input"
    check_equal("worked example output", run(program).rstrip(), published_output.rstrip(), log)
    check_equal("boundary output", run(definition + boundary_call).rstrip(), boundary_output.rstrip(), log)

    rows = tuple((n, int(a), int(b)) for n, a, b in (line.split() for line in published_input.splitlines()))
    namespace = {}
    exec(definition + "\nFIXTURE = " + fixture_call.split("\n")[0], namespace)
    check_equal("published input matches the fixture", rows, namespace["FIXTURE"], log)

    # No hidden state: two calls in one process give the same text, input unchanged
    twice = (definition + f"\nrows = {list(rows)!r}\nround_robin(rows, 3)\nprint('<split>')\n"
             f"round_robin(rows, 3)\nassert rows == {list(rows)!r}\n")
    first, second = run(twice).split("<split>\n")
    check_equal("second call equals first call", second.rstrip(), first.rstrip(), log)

    # Behaviour preserved: same output as the original program, which typed its input
    original = blocks(subprocess.run(["git", "-C", str(ROOT), "show", f"{ORIGINAL_COMMIT}:{PATH}"],
                                     capture_output=True, text=True, check=True).stdout, "python")[0]
    random.seed(5)
    for case in range(25):
        procs = [(f"p{i}", random.randint(0, 12), random.randint(1, 9)) for i in range(1, random.randint(1, 5) + 1)]
        q = random.randint(1, 4)
        stdin = f"{len(procs)}\n" + "".join(f"{n} {a} {b}\n" for n, a, b in procs) + f"{q}\n"
        new = run(definition + f"\nround_robin({procs!r}, {q})")
        check_equal(f"same as original, case {case}: {procs} q={q}", from_gantt(new), from_gantt(run(original, stdin)), log)

    try:
        check_equal("deliberate wrong result", run(program).rstrip(),
                    published_output.replace("p1: 11", "p1: 12").rstrip(), [])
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
