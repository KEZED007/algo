#!/usr/bin/env python3
"""R61-T003: compile both C++ programs published in the article, assert their
real output equals the published output blocks, and cross-check the two methods
against each other and a separate recursive oracle. Exits non-zero on failure."""
import functools
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/extra/algorithms/string-algorithms/levenshtein-distance-algorithm.md"
EVIDENCE = pathlib.Path(__file__).resolve().parent / "evidence.txt"
FIXTURES = [("kitten", "sitting"), ("", "abc"), ("abc", ""), ("", ""), ("same", "same"), ("flaw", "lawn")]


@functools.lru_cache(None)
def oracle(a, b):
    if not a or not b:
        return len(a) + len(b)
    return min(oracle(a[1:], b) + 1, oracle(a, b[1:]) + 1, oracle(a[1:], b[1:]) + (a[0] != b[0]))


def check_equal(label, actual, expected, log):
    log.append(f"[{label}]\n  expected: {expected!r}\n  actual:   {actual!r}")
    assert actual == expected, f"{label}: expected {expected!r}, got {actual!r}"


def build_and_run(code, tmp, name):
    src, exe = pathlib.Path(tmp, name + ".cpp"), pathlib.Path(tmp, name)
    src.write_text(code)
    # check=True propagates compile and run failures
    subprocess.run(["c++", "-std=c++17", "-Wall", "-Werror", str(src), "-o", str(exe)], check=True)
    return subprocess.run([str(exe)], capture_output=True, text=True, check=True).stdout


def main():
    text = DOC.read_text()
    programs = re.findall(r"```cpp\n(.*?)```", text, re.S)
    outputs = re.findall(r"```text\n(.*?)```", text, re.S)
    assert len(programs) == 2 and len(outputs) == 2, "expected 2 C++ programs and 2 output blocks"
    original, two_row = programs
    log = []

    with tempfile.TemporaryDirectory() as tmp:
        for name, code, published in (("original", original, outputs[0]), ("two_row", two_row, outputs[1])):
            check_equal(f"{name} program output", build_and_run(code, tmp, name).rstrip(), published.rstrip(), log)

        # Same fixtures through both published methods, in one program
        calls = "".join(f'cout << full.calculateDistance("{a}", "{b}") << " " << '
                        f'twoRowDistance("{a}", "{b}", false) << endl;' for a, b in FIXTURES)
        combined = (original.split("// Demonstration class")[0]
                    + two_row.split("int main()")[0]
                    + "int main() { LevenshteinDistance full; " + calls + " }")
        got = build_and_run(combined, tmp, "combined").splitlines()
        for (a, b), line in zip(FIXTURES, got, strict=True):
            d = oracle(a, b)
            check_equal(f"full and two-row on {a!r}, {b!r}", line, f"{d} {d}", log)

        try:
            check_equal("deliberate wrong result", got[0], "4 4", [])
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
