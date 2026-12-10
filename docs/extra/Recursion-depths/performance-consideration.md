---
id: recursion-depth-performance
title: Recursion Depth and Performance
sidebar_label: Performance Considerations
sidebar_position: 4
description: Understanding how recursion depth affects algorithm performance.
tags: [performance, recursion, optimization]
---


# Recursion Depth and Performance

Recursion depth can affect the performance and efficiency of your program. High depths increase memory usage and may lead to stack overflows. Here are ways to optimize recursive functions.

## Optimizing Recursive Functions
1. **Tail Recursion**: Some languages optimize tail-recursive functions to reduce stack usage.
2. **Memoization**: Store previous results to reduce duplicate calls, especially in algorithms like Fibonacci.
3. **Iterative Solutions**: Convert recursive functions to iterative when feasible.

## Example
In cases like calculating large Fibonacci numbers, use memoization to avoid repeated calls. Memoization does **not** reduce the maximum recursion depth: the first chain of calls still goes from `n` down to `1`. To remove the depth, use a loop instead.

The program below computes Fibonacci numbers for `n >= 0` and records how many calls were made and how deep the recursion went.

```python
def fib(n, memo, stats, depth=1):
    stats["calls"] += 1
    stats["max_depth"] = max(stats["max_depth"], depth)
    if n <= 1:  # base case: fib(0) = 0 and fib(1) = 1
        return n
    if n not in memo:  # work out each n only once
        first = fib(n - 1, memo, stats, depth + 1)  # goes all the way down to fib(1)
        second = fib(n - 2, memo, stats, depth + 1)  # for n > 3 this is already in memo
        memo[n] = first + second
    return memo[n]


def run(n):
    memo, stats = {}, {"calls": 0, "max_depth": 0}
    result = fib(n, memo, stats)
    print(f"n={n} result={result} calls={stats['calls']} max_depth={stats['max_depth']} memo={memo}")


run(5)
run(0)
```

Output:

```text
n=5 result=5 calls=9 max_depth=5 memo={2: 1, 3: 2, 4: 3, 5: 5}
n=0 result=0 calls=1 max_depth=1 memo={}
```

The memo for `fib(5)` is filled from the bottom of the call chain upwards:

| Stored | `first` + `second` |
|--------|--------------------|
| `memo[2] = 1` | `fib(1)` + `fib(0)` = 1 + 0 |
| `memo[3] = 2` | `fib(2)` + `fib(1)` = 1 + 1 |
| `memo[4] = 3` | `fib(3)` + `fib(2)` = 2 + 1 |
| `memo[5] = 5` | `fib(4)` + `fib(3)` = 3 + 2 |

Without the memo, `fib(5)` makes 15 calls instead of 9, but its depth is still 5. Because the depth grows with `n`, a large input such as `fib(5000, ...)` raises `RecursionError` under Python's default recursion limit, even with the memo.

**Boundary case:** `n = 0` is already a base case, so there is one call and nothing is stored.
