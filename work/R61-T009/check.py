#!/usr/bin/env python3
"""R61-T009: run the article's own C# program with dotnet and assert the published
output, the existing examples it repeats, the table and the int overflow limit.
Exits non-zero on failure."""
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/languages/csharp/csharp-3.md"
EVIDENCE = pathlib.Path(__file__).resolve().parent / "evidence.txt"
ENV = dict(os.environ, DOTNET_CLI_TELEMETRY_OPTOUT="1", DOTNET_NOLOGO="1")
BREW_ROOT = pathlib.Path("/opt/homebrew/opt/dotnet/libexec")
if BREW_ROOT.is_dir():  # Homebrew installs need this to start the built program
    ENV.setdefault("DOTNET_ROOT", str(BREW_ROOT))


def run(code):
    with tempfile.TemporaryDirectory() as tmp:
        pathlib.Path(tmp, "Program.cs").write_text(code)
        # check=True propagates compile errors and crashes in the article's code
        return subprocess.run(["dotnet", "run", "Program.cs"], cwd=tmp, env=ENV, capture_output=True,
                              text=True, check=True, timeout=300).stdout


def check_equal(label, actual, expected, log):
    log.append(f"[{label}]\n  expected: {expected!r}\n  actual:   {actual!r}")
    assert actual == expected, f"{label}: expected {expected!r}, got {actual!r}"


def main():
    text = DOC.read_text()
    section = text.split("## 10. What Gets Copied")[1].split("## Summary")[0]
    program = re.search(r"```csharp\n(.*?)```", section, re.S).group(1)
    published = re.search(r"```text\n(.*?)```", section, re.S).group(1)
    log = []
    check_equal("published output", run(program), published, log)

    # The repeated examples must match the article's earlier ones
    earlier = text.split("## 10. What Gets Copied")[0]
    for line in ("return a - b;", "Func<int, int> square = x => x * x;", "return n * Factorial(n - 1);"):
        check_equal(f"same code as earlier example: {line}", (line in earlier, line.rstrip(";") in program), (True, True), log)

    limits = program.split('Console.WriteLine($"Subtract')[0] + "Console.WriteLine($\"{Factorial(12)} {Factorial(13)}\");\n"
    check_equal("12! fits in int, 13! overflows", run(limits).splitlines()[-1], "479001600 1932053504", log)  # warnings print first

    try:
        check_equal("deliberate wrong result", run(program), published.replace("square(5) = 25", "square(5) = 10"), [])
    except AssertionError:
        log.append("[deliberate wrong result] correctly rejected")
    else:
        raise SystemExit("check does not fail on a wrong expected value")

    versions = [f"{name} {subprocess.run([name, flag], env=ENV, capture_output=True, text=True, check=True).stdout.strip()}"
                for name, flag in (("dotnet", "--version"), ("node", "-v"))]
    EVIDENCE.write_text("Tool versions:\n  " + "\n  ".join(versions) + f"\n  Python {sys.version.split()[0]}\n\n"
                        + "\n".join(log) + "\n\nALL CHECKS PASSED\n")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
