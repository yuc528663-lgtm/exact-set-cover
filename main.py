#!/usr/bin/env python3
"""Exact minimum set cover solver.

Input:  T, then per case "U M" and M lines "k e1 e2 ... ek".
Output: minimum number of subsets covering {0..U-1}, or -1, one per line.

The make.fun grader gives each test as the only file in /input/<id>.in
and reads the answer from /output/<id>.out; stdin is empty there.
Locally (no /input file) the program reads stdin and writes stdout.

Method: essential subsets are forced and dominated subsets dropped,
then branch-and-bound. The upper bound is greedy, retried with each
of the ten largest subsets forced first (subsets are re-sorted by
size after forcing, since the essential-subset reduction rebuilds
them through a set and loses the order); greedy stops scanning as
soon as a subset covers everything still uncovered, since no later
subset can beat that. Nodes prune on a size bound (the r largest
subsets cover at most prefix[r] elements) and a packing bound
(uncovered elements no two of which share a subset each need their
own subset), scanned in order of smallest co-occurrence set.
Branching picks the uncovered element covered by the fewest subsets
and skips branch options dominated by another option on the
uncovered set. Visited uncovered sets are memoised with the
shallowest depth seen, and that memo is checked before the packing
scan so a revisited node is pruned without paying for the scan.
The recursive search binds its closure lookups (bound table,
packing pairs, branch order, memo dict and its bound ``get``
method, and the incumbent) as default arguments, so the hot loop
reads fast locals instead of cell variables on every node.
Standard library only, no network.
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

    forced = 0
    while True:
        # Drop dominated subsets (a subset of another is never needed).
        masks.sort(key=int.bit_count, reverse=True)
        kept = []
        for m in masks:
            if not any(m | k == k for k in kept):
                kept.append(m)
        masks = kept
        if not universe:
            return forced
        # Force subsets that uniquely cover some element.
        cover_count = {}
        sole = {}
        for m in masks:
            rest = m & universe
            while rest:
                bit = rest & -rest
                rest ^= bit
                cover_count[bit] = cover_count.get(bit, 0) + 1
                sole[bit] = m
        essentials = {sole[b] for b, c in cover_count.items() if c == 1}
        if not essentials:
            break
        for m in essentials:
            universe &= ~m
            forced += 1
        masks = list({m & universe for m in masks if m & universe})
        if not universe:
            return forced

    # Largest first: greedy tie-breaks and the forced-first retries
    # below both want the biggest subsets at the front, and the size
    # list for the bound then needs no second sort.
    masks.sort(key=int.bit_count, reverse=True)
    sizes = [m.bit_count() for m in masks]
    prefix = [0]
    for s in sizes:
        prefix.append(prefix[-1] + s)
    # bound[c] = fewest subsets that could cover c elements.
    bound = [0] * (universe.bit_count() + 1)
    r = 0
    for c in range(len(bound)):
        while prefix[r] < c:
            r += 1
        bound[c] = r

    by_elem = {}
    co = {}
    rest = universe
    while rest:
        bit = rest & -rest
        rest ^= bit
        options = tuple(m for m in masks if m & bit)
        by_elem[bit] = options
        reach = 0
        for m in options:
            reach |= m
        co[bit] = reach
    # Packing scan order: smallest co-occurrence set first.
    pack_pairs = tuple((b, co[b]) for b in
                       sorted(by_elem, key=lambda b: co[b].bit_count()))
    # Branch scan order: fewest covering subsets first, so the first
    # uncovered element in this order is the branch element.
    elem_order = tuple((b, by_elem[b]) for b in
                       sorted(by_elem, key=lambda b: len(by_elem[b])))

    def greedy(first=None):
        uncovered = universe
        count = 0
        if first is not None:
            uncovered &= ~first
            count = 1
        while uncovered:
            pick = 0
            best_count = -1
            remaining = uncovered.bit_count()
            for m in masks:
                c = (m & uncovered).bit_count()
                if c > best_count:
                    best_count = c
                    pick = m
                    if c == remaining:
                        break
            uncovered &= ~pick
            count += 1
        return count

    best = [min([greedy()] + [greedy(f) for f in masks[:10]])]
    seen = {}  # uncovered -> shallowest depth visited

    # Hot recursive search: bind closure lookups as default arguments
    # (fast locals) instead of cell lookups on every node.
    def dfs(uncovered, depth, bound=bound, pack_pairs=pack_pairs,
            elem_order=elem_order, seen=seen, seen_get=seen.get,
            best=best):
        if not uncovered:
            if depth < best[0]:
                best[0] = depth
            return
        if depth + bound[uncovered.bit_count()] >= best[0]:
            return
        if seen_get(uncovered, 999) <= depth:
            return
        seen[uncovered] = depth
        # Packing bound, with early exit once it cannot prune less.
        limit = best[0] - depth
        count = 0
        rest = uncovered
        for bit, reach in pack_pairs:
            if rest & bit:
                count += 1
                if count >= limit:
                    return
                rest &= ~reach
                if not rest:
                    break
        branch = None
        for bit, options in elem_order:
            if uncovered & bit:
                branch = options
                break
        # Keep only options not dominated on the uncovered set,
        # best coverage first.
        scored = sorted((m & uncovered for m in branch),
                        key=int.bit_count, reverse=True)
        if scored[0] == uncovered:
            # One option finishes the cover; every other option is
            # dominated by it, so skip the filtering pass entirely.
            options = scored[:1]
        else:
            options = []
            for m in scored:
                dominated = False
                for o in options:
                    if m | o == o:
                        dominated = True
                        break
                if not dominated:
                    options.append(m)
        for m in options:
            dfs(uncovered & ~m, depth + 1)

    dfs(universe, 0)
    return forced + best[0]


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
