#!/usr/bin/env python3
"""R61-T007: compile the article's own greedyGraphColoring and assert the published
output, the one-vertex boundary case and the step-by-step table. Also checks that
random graphs get a proper coloring using at most max-degree + 1 colors, as the
article's summary claims. Exits non-zero on failure."""
import pathlib
import random
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/extra/greedy-algorithms/Graph-Coloring.md"
EVIDENCE = pathlib.Path(__file__).resolve().parent / "evidence.txt"

# The article's main() is replaced by one that reads "V E" then E edges from stdin
READ_MAIN = """
int main() {
    int V, E, a, b;
    scanf("%d %d", &V, &E);
    vector<vector<int>> graph(V);
    while (E--) { scanf("%d %d", &a, &b); graph[a].push_back(b); graph[b].push_back(a); }
    greedyGraphColoring(graph, V);
}
"""
STEP = 'printf("STEP %d", u); for (int c : result) printf(" %d", c); printf("\\n");\n'
ASSIGN = "        result[u] = cr;\n"


def check_equal(label, actual, expected, log):
    log.append(f"[{label}]\n  expected: {expected!r}\n  actual:   {actual!r}")
    assert actual == expected, f"{label}: expected {expected!r}, got {actual!r}"


def build(code, tmp, name):
    src, exe = pathlib.Path(tmp, name + ".cpp"), pathlib.Path(tmp, name)
    src.write_text(code)
    # check=True propagates compile and run failures
    subprocess.run(["c++", "-std=c++17", "-Wall", str(src), "-o", str(exe)], check=True)
    return str(exe)


def run(exe, stdin=""):
    return subprocess.run([exe], input=stdin, capture_output=True, text=True, check=True).stdout


def main():
    text = DOC.read_text()
    program = re.search(r"```cpp\n(.*?)```", text, re.S).group(1)
    published = re.findall(r"```text\n(.*?)```", text, re.S)
    boundary_main = re.findall(r"```cpp\n(.*?)```", text, re.S)[1]
    function = program.split("int main()")[0]
    log = []

    with tempfile.TemporaryDirectory() as tmp:
        check_equal("published output", run(build(program, tmp, "article")), published[0], log)
        check_equal("boundary output", run(build(function + boundary_main, tmp, "boundary")), published[1], log)

        assert function.count(ASSIGN) == 1, "article code changed, cannot find the assignment"
        header = "#include <cstdio>\n"
        traced = build(header + program.replace(ASSIGN, ASSIGN + STEP), tmp, "traced")
        plain = build(header + function + READ_MAIN, tmp, "plain")

        steps = [line.split()[2:] for line in run(traced).splitlines() if line.startswith("STEP")]
        table = re.findall(r"^\| (\d) \|.*\| (\d) \| `\[(.*?)\]` \|$", text, re.M)
        check_equal("table: chosen color and result after each step",
                    [(int(u), int(c), c2) for u, c, c2 in table],
                    [(u, int(row[u]), ", ".join(row)) for u, row in enumerate(steps, start=1)], log)

        # The neighbor column must match the edges in the article's own main()
        pushes = re.findall(r"graph\[(\d+)\]\.push_back\((\d+)\)", program)
        listed = re.findall(r"^\| (\d) \| (`\d`(?:, `\d`)*) \|", text, re.M)
        check_equal("table: neighbors",
                    [(u, re.findall(r"\d", cell)) for u, cell in listed],
                    [(str(u), [b for a, b in pushes if a == str(u)]) for u in range(1, len(steps) + 1)], log)

        random.seed(7)
        for case in range(60):
            v = random.randint(1, 9)
            pairs = [(a, b) for a in range(v) for b in range(a)]
            chosen = random.sample(pairs, random.randint(0, len(pairs)))
            stdin = f"{v} {len(chosen)}\n" + "".join(f"{a} {b}\n" for a, b in chosen)
            colors = [int(line.split()[1]) for line in run(plain, stdin).splitlines()[1:]]
            degree = [sum(i in e for e in chosen) for i in range(v)]
            assert all(colors[a] != colors[b] for a, b in chosen), f"improper coloring in case {case}"
            assert max(colors) + 1 <= max(degree) + 1, f"more than max degree + 1 colors in case {case}"
        log.append("[60 random graphs] proper coloring, at most max-degree + 1 colors")

        try:
            check_equal("deliberate wrong result", run(build(program, tmp, "wrong")), published[0].replace("3\t0", "3\t1"), [])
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
