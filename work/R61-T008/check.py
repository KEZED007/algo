#!/usr/bin/env python3
"""R61-T008: run the article's own sumAll JavaScript with Node and assert the
published outputs, the empty/array/spread/string contrasts and the table.
Exits non-zero on failure."""
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/programming-fundamentals/functions/arguments-vs-parameters.md"
EVIDENCE = pathlib.Path(__file__).resolve().parent / "evidence.txt"


def run(code):
    # check=True propagates a crash in the article's code
    return subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True, timeout=20).stdout


def check_equal(label, actual, expected, log):
    log.append(f"[{label}]\n  expected: {expected!r}\n  actual:   {actual!r}")
    assert actual == expected, f"{label}: expected {expected!r}, got {actual!r}"


def main():
    text = DOC.read_text()
    section = text.split("#### A. JavaScript")[1].split("#### B. Python")[0]
    first, second = re.findall(r"```javascript\n(.*?)```", section, re.S)
    out_first, out_second = re.findall(r"```text\n(.*?)```", section, re.S)
    function = first.split("\n// 5 arguments")[0]
    log = []

    check_equal("worked example", run(first), out_first, log)
    check_equal("contrast calls", run(function + "\n" + second), out_second, log)

    # The table: each row's call, the shape of `numbers`, and its result, against a real run
    rows = re.findall(r"^\| `(sumAll\(.*?\))` \| `(.*?)` \| `(.*?)` \|", section, re.M)
    assert len(rows) == 4, "expected 4 table rows"
    for call, shape, result in rows:
        probe = function.replace("return numbers", "console.log(JSON.stringify(numbers)); return numbers")
        shown = run(probe + f"\nconsole.log(JSON.stringify({call}));").splitlines()
        check_equal(f"table row {call}: numbers", shown[0], shape.replace(" ", ""), log)
        check_equal(f"table row {call}: result", json.loads(shown[1]), json.loads(result) if not result.startswith('"') else result.strip('"'), log)

    try:
        check_equal("deliberate wrong result", run(first), "16\n", [])
    except AssertionError:
        log.append("[deliberate wrong result] correctly rejected")
    else:
        raise SystemExit("check does not fail on a wrong expected value")

    node = subprocess.run(["node", "-v"], capture_output=True, text=True, check=True).stdout.strip()
    EVIDENCE.write_text(f"Tool versions:\n  node {node}\n  Python {sys.version.split()[0]}\n\n"
                        + "\n".join(log) + "\n\nALL CHECKS PASSED\n")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
