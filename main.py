#!/usr/bin/env python3
"""Exact minimum set cover solver.

Input:  T, then per case "U M" and M lines "k e1 e2 ... ek".
Output: minimum number of subsets covering {0..U-1}, or -1, one per line.

Method: bitmask branch-and-bound.
- Duplicate, empty and dominated subsets are removed up front.
- A greedy cover gives the first upper bound.
- Branching picks the uncovered element covered by the fewest subsets
  (most-constrained first); every cover must use one of those subsets.
- Lower bounds: ceil(uncovered / largest subset) and a packing bound
  (a set of uncovered elements no two of which share a subset needs
  one subset each).
- Memoisation on the uncovered mask prunes revisited states.
Standard library only, no network.
"""
import sys

sys.setrecursionlimit(10000)


def solve_one(universe, masks):
    if universe == 0:
        return 0
    # Dedupe, drop empty, check feasibility.
    masks = list({m for m in masks if m})
    union = 0
    for m in masks:
        union |= m
    if union != universe:
        return -1
    # Drop dominated subsets (a subset of another is never needed:
    # swapping it for the larger one keeps any cover a cover).
    masks.sort(key=lambda m: -m.bit_count())
    kept = []
    for m in masks:
        if not any(m | k == k for k in kept):
            kept.append(m)
    masks = kept
    max_size = masks[0].bit_count()

    # Subsets covering each element.
    by_elem = {}
    rest = universe
    while rest:
        bit = rest & -rest
        rest ^= bit
        by_elem[bit] = [m for m in masks if m & bit]

    # Co-occurrence: elements sharing a subset with e (for packing bound).
    co = {}
    for bit, options in by_elem.items():
        reach = 0
        for m in options:
            reach |= m
        co[bit] = reach

    # Greedy upper bound, retried with each subset forced first.
    def greedy(uncovered, count):
        while uncovered:
            pick = max(masks, key=lambda m: (m & uncovered).bit_count())
            uncovered &= ~pick
            count += 1
        return count

    best = greedy(universe, 0)
    for m in masks:
        cand = greedy(universe & ~m, 1)
        if cand < best:
            best = cand

    seen = {}

    def packing_bound(uncovered):
        # Greedy maximal packing of pairwise non-co-coverable elements.
        count = 0
        rest = uncovered
        while rest:
            bit = rest & -rest
            count += 1
            rest &= ~co[bit]
        return count

    def search(uncovered, depth):
        nonlocal best
        if not uncovered:
            if depth < best:
                best = depth
            return
        # Lower bounds.
        need = -(-uncovered.bit_count() // max_size)
        if depth + need >= best:
            return
        if depth + packing_bound(uncovered) >= best:
            return
        prev = seen.get(uncovered)
        if prev is not None and prev <= depth:
            return
        seen[uncovered] = depth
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
        # Try the subsets covering the most still-uncovered first.
        ordered = sorted(
            branch_options,
            key=lambda m: -(m & uncovered).bit_count(),
        )
        for m in ordered:
            search(uncovered & ~m, depth + 1)

    search(universe, 0)
    return best


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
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
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))


if __name__ == "__main__":
    main()
