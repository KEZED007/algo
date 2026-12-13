#!/usr/bin/env python3
"""R61-T010: compile the article's own C++ Solution and test main, assert the published
output, and show that a one-operation mutant (built only in a temp folder) passes the
two article examples but is caught by the chain case. Exits non-zero on failure."""
import pathlib
import random
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/dsa-problems/medium/number-of-provinces.md"
EVIDENCE = pathlib.Path(__file__).resolve().parent / "evidence.txt"
HEADER = "#include <iostream>\n#include <vector>\nusing namespace std;\n"
CALL = "dfs(i, isConnected, visit);"
READ_MAIN = """
int main() {
    int n; cin >> n;
    vector<vector<int>> m(n, vector<int>(n));
    for (auto& row : m) for (int& x : row) cin >> x;
    cout << Solution().findCircleNum(m) << endl;
}
"""


def check_equal(label, actual, expected, log):
    log.append(f"[{label}]\n  expected: {expected!r}\n  actual:   {actual!r}")
    assert actual == expected, f"{label}: expected {expected!r}, got {actual!r}"


def build(code, tmp, name):
    src, exe = pathlib.Path(tmp, name + ".cpp"), pathlib.Path(tmp, name)
    src.write_text(code)
    # check=True propagates compile and run failures
    subprocess.run(["c++", "-std=c++17", "-Wall", "-Werror", str(src), "-o", str(exe)], check=True)
    return str(exe)


def run(exe, stdin=""):
    return subprocess.run([exe], input=stdin, capture_output=True, text=True, check=True, timeout=20).stdout


def count_groups(m):  # independent answer: union-find
    parent = list(range(len(m)))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for i, row in enumerate(m):
        for j, x in enumerate(row):
            if x:
                parent[find(i)] = find(j)
    return len({find(i) for i in parent})


def main():
    text = DOC.read_text()
    blocks = re.findall(r"```cpp\n(.*?)```", text, re.S)
    solution, test_main = blocks[0], blocks[1]
    published = re.findall(r"```text\n(.*?)```", text, re.S)[-1]
    log = []

    with tempfile.TemporaryDirectory() as tmp:
        check_equal("published output", run(build(HEADER + solution + test_main, tmp, "good")), published, log)

        assert solution.count(CALL) == 2, "article code changed, cannot create the mutant"
        mutant = solution.replace(CALL, "visit[i] = true;", 1)  # first one is inside dfs
        mutated = run(build(HEADER + mutant + test_main, tmp, "mutant"))
        check_equal("mutant output: only the chain differs", mutated.split(), ["2", "3", "1", "2"], log)
        table = re.findall(r"^\|[^|]+\| (\d) \| (\d) \|", text, re.M)
        check_equal("table matches real runs", [list(column) for column in zip(*table)],
                    [published.split(), mutated.split()], log)

        exe = build(HEADER + solution + READ_MAIN, tmp, "random")
        random.seed(10)
        for case in range(100):
            n = random.randint(1, 8)
            m = [[int(i == j) for j in range(n)] for i in range(n)]
            for i in range(n):
                for j in range(i):
                    m[i][j] = m[j][i] = int(random.random() < 0.25)
            stdin = f"{n}\n" + " ".join(str(x) for row in m for x in row)
            assert int(run(exe, stdin)) == count_groups(m), f"wrong answer in random case {case}: {m}"
        log.append("[100 random graphs] article code agrees with an independent union-find")

        try:
            check_equal("deliberate wrong result", run(str(pathlib.Path(tmp, "good"))), published.replace("3", "4"), [])
        except AssertionError:
            log.append("[deliberate wrong result] correctly rejected")
        else:
            raise SystemExit("check does not fail on a wrong expected value")

    versions = [subprocess.run(c, capture_output=True, text=True, check=True).stdout.splitlines()[0]
                for c in (["c++", "--version"], ["node", "-v"])] + [f"Python {sys.version.split()[0]}"]
    EVIDENCE.write_text("Tool versions:\n  " + "\n  ".join(versions) + "\n\n" + "\n".join(log) + "\n\nALL CHECKS PASSED\n")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
