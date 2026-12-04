#!/usr/bin/env python3
"""R61-T001: run the PHP examples published in docs/languages/php/php-8.md
("Creating Strings") and assert that their real output matches the published
output blocks and the expected literals. Exits non-zero on any failure."""
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/languages/php/php-8.md"
EVIDENCE = pathlib.Path(__file__).resolve().parent / "evidence.txt"


def section(text, heading):
    m = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    assert m, f"section not found: {heading}"
    return m.group(1)


def fences(body, lang):
    return re.findall(rf"```{lang}\n(.*?)```", body, re.S)


def run_php(code):
    with tempfile.NamedTemporaryFile("w", suffix=".php", delete=False) as f:
        f.write(code)
    # check=True propagates a php failure as CalledProcessError
    return subprocess.run(["php", f.name], capture_output=True, text=True, check=True).stdout


def check_equal(label, actual, expected, log):
    log.append(f"[{label}]\n  expected: {expected!r}\n  actual:   {actual!r}")
    assert actual == expected, f"{label}: expected {expected!r}, got {actual!r}"


def main():
    log = []
    body = section(DOC.read_text(), "Creating Strings")
    php, out = fences(body, "php"), fences(body, "text")
    assert len(php) == 2 and len(out) == 2, "expected 2 php blocks and 2 output blocks"
    worked, boundary = php

    # Worked example: literal input -> published output, produced by the real code
    check_equal("worked example", run_php(worked), "Hello, Alice!", log)
    check_equal("worked example vs published output", run_php(worked), out[0].rstrip("\n"), log)

    # Same code plus an assertion that single and double quotes give equal text
    probe = worked.replace("?>", "echo '|', var_export($single === $double, true);\n?>")
    check_equal("single == double", run_php(probe), "Hello, Alice!|true", log)

    # Boundary: single quotes do not interpolate
    check_equal("boundary", run_php(boundary), "Hello, $name!", log)
    check_equal("boundary vs published output", run_php(boundary), out[1].rstrip("\n"), log)

    # Deliberate wrong result: the check must fail on it
    try:
        check_equal("deliberate wrong result", run_php(worked), "Hello, Bob!", [])
    except AssertionError:
        log.append("[deliberate wrong result] correctly rejected")
    else:
        raise SystemExit("check does not fail on a wrong expected value")

    versions = [
        subprocess.run(c, capture_output=True, text=True).stdout.splitlines()[0]
        for c in (["php", "-v"], ["node", "-v"])
    ] + [f"Python {sys.version.split()[0]}"]
    EVIDENCE.write_text("Tool versions:\n  " + "\n  ".join(versions) + "\n\n" + "\n".join(log) + "\n\nALL CHECKS PASSED\n")
    print(EVIDENCE.read_text())


if __name__ == "__main__":
    main()
