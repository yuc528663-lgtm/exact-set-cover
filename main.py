#!/usr/bin/env python3
"""Exact minimum set cover solver.

Input:  T, then per case "U M" and M lines "k e1 e2 ... ek".
Output: minimum number of subsets covering {0..U-1}, or -1, one per line.

The make.fun grader gives each test as the only file in /input/<id>.in
and reads the answer from /output/<id>.out; stdin is empty there.
Locally (no /input file) the program reads stdin and writes stdout.

Method: lower bound first, then a depth-first decision search
"can k subsets cover?" for k = lower bound, lower bound + 1, ...
up to the greedy cover size. Branching picks the uncovered element
covered by the fewest subsets; a packing bound (uncovered elements
no two of which share a subset each need their own subset) and the
size bound prune. Duplicate, empty and dominated subsets are removed
up front. Standard library only, no network.
"""
import os
import sys

sys.setrecursionlimit(10000)


def solve_one(universe, masks):
    if universe == 0:
        return 0
    masks = list({m for m in masks if m})
    union = 0
    for m in masks:
        union |= m
    if union != universe:
        return -1
    # Drop dominated subsets (a subset of another is never needed).
    masks.sort(key=lambda m: -m.bit_count())
    kept = []
    for m in masks:
        if not any(m | k == k for k in kept):
            kept.append(m)
    masks = kept
    max_size = masks[0].bit_count()

    # Subsets covering each element, and co-occurrence masks.
    by_elem = {}
    rest = universe
    while rest:
        bit = rest & -rest
        rest ^= bit
        by_elem[bit] = [m for m in masks if m & bit]
    co = {}
    for bit, options in by_elem.items():
        reach = 0
        for m in options:
            reach |= m
        co[bit] = reach

    def packing_bound(uncovered):
        count = 0
        rest = uncovered
        while rest:
            bit = rest & -rest
            count += 1
            rest &= ~co[bit]
        return count

    # Greedy upper bound, retried with each subset forced first.
    def greedy(uncovered, count):
        while uncovered:
            pick = max(masks, key=lambda m: (m & uncovered).bit_count())
            uncovered &= ~pick
            count += 1
        return count

    upper = greedy(universe, 0)

    lower = max(-(-universe.bit_count() // max_size),
                packing_bound(universe))

    # Decision search: can `remaining` subsets cover `uncovered`?
    failed = set()

    def can_cover(uncovered, remaining):
        if not uncovered:
            return True
        if remaining == 0:
            return False
        if -(-uncovered.bit_count() // max_size) > remaining:
            return False
        if packing_bound(uncovered) > remaining:
            return False
        key = (uncovered, remaining)
        if key in failed:
            return False
        # Branch on the uncovered element with fewest covering subsets.
        rest = uncovered
        branch_options = None
        while rest:
            bit = rest & -rest
            rest ^= bit
            options = by_elem[bit]
            if branch_options is None or len(options) < len(branch_options):
                branch_options = options
                if len(options) == 1:
                    break
        ordered = sorted(branch_options,
                         key=lambda m: -(m & uncovered).bit_count())
        for m in ordered:
            if can_cover(uncovered & ~m, remaining - 1):
                return True
        failed.add(key)
        return False

    for k in range(lower, upper):
        if can_cover(universe, k):
            return k
    return upper


def solve(data):
    if not data:
        return ""
    pos = 0
    t = data[pos]
    pos += 1
    out = []
    for _ in range(t):
        if pos + 1 >= len(data):
            break
        u, m = data[pos], data[pos + 1]
        pos += 2
        masks = []
        for _ in range(m):
            if pos >= len(data):
                break
            k = data[pos]
            pos += 1
            mask = 0
            for e in data[pos:pos + k]:
                if 0 <= e < u:
                    mask |= 1 << e
            pos += k
            masks.append(mask)
        out.append(str(solve_one((1 << u) - 1 if u else 0, masks)))
    return "\n".join(out) + ("\n" if out else "")


def main():
    # Grader mode: one input file in /input, answer to /output/<id>.out.
    try:
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = list(map(int, fh.read().split()))
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join("/output", out_name), "w") as fh:
            fh.write(solve(data))
        return
    data = list(map(int, sys.stdin.buffer.read().split()))
    sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
