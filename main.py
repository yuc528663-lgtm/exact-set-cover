import os
import sys
from bisect import bisect_left


def solve_one(u, raw_masks):
    if u == 0:
        return 0
    full = (1 << u) - 1

    masks = []
    seen = set()
    union = 0
    for m in raw_masks:
        m &= full
        if m and m not in seen:
            seen.add(m)
            masks.append(m)
            union |= m
    if union != full:
        return -1

    # Iteratively force essential subsets.  Between rounds, restrict the
    # subsets to the still-uncovered elements and drop duplicates, empty
    # subsets, and dominated subsets (a subset of another subset).
    forced = 0
    uncovered = full
    sets = masks
    while uncovered:
        restricted = []
        seen = set()
        for s in sets:
            s &= uncovered
            if s and s not in seen:
                seen.add(s)
                restricted.append(s)
        restricted.sort(key=int.bit_count, reverse=True)
        kept = []
        for s in restricted:
            for t in kept:
                if s | t == t:  # s is dominated by t
                    break
            else:
                kept.append(s)
        sets = kept

        counts = [0] * u
        sole = [0] * u
        for s in sets:
            mm = s
            while mm:
                lsb = mm & -mm
                e = lsb.bit_length() - 1
                counts[e] += 1
                sole[e] = s
                mm ^= lsb

        essential = set()
        mm = uncovered
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            if counts[e] == 0:
                return -1
            if counts[e] == 1:
                essential.add(sole[e])
            mm ^= lsb
        if not essential:
            break
        for s in essential:
            forced += 1
            uncovered &= ~s

    if not uncovered:
        return forced

    sets.sort(key=int.bit_count, reverse=True)

    # Greedy upper bound, retried with each of the ten largest subsets
    # forced as the first pick.
    def greedy(first=None):
        rem = uncovered
        cnt = 0
        if first is not None:
            rem &= ~first
            cnt = 1
        while rem:
            rem_count = rem.bit_count()
            best_s = 0
            best_gain = -1
            for s in sets:
                g = (s & rem).bit_count()
                if g > best_gain:
                    best_gain = g
                    best_s = s
                    if g == rem_count:
                        break
            if best_gain <= 0:
                return 1 << 30
            rem &= ~best_s
            cnt += 1
        return cnt

    best = greedy()
    for s in sets[:10]:
        cand = greedy(s)
        if cand < best:
            best = cand

    # Per-element data: covering subsets and the co-occurrence mask (every
    # element that some subset can cover together with this one).
    covering = [[] for _ in range(u)]
    co = [0] * u
    for s in sets:
        mm = s
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            covering[e].append(s)
            co[e] |= s
            mm ^= lsb

    live = [e for e in range(u) if (uncovered >> e) & 1]
    # Branching scans this order, so the first uncovered element found is
    # one with the fewest covering subsets.
    elem_order = sorted(live, key=lambda e: (len(covering[e]), co[e].bit_count()))
    # Packing scans this order: smallest co-occurrence set first.
    packing_order = sorted(
        live, key=lambda e: ((co[e] & uncovered).bit_count(), len(covering[e]))
    )

    # Size bound: prefix sums of the largest subset sizes.  Covering r
    # elements needs at least the smallest t with pref[t] >= r; tabulate
    # that t for every possible r so the search is a list lookup.
    pref = [0]
    for s in sets:
        pref.append(pref[-1] + s.bit_count())
    need_by_count = [bisect_left(pref, c) for c in range(u + 1)]
    # Hot-loop forms of the pre-sorted orders: (element bit, payload).
    packing_pairs = [(1 << e, co[e]) for e in packing_order]
    elem_pairs = [(1 << e, covering[e]) for e in elem_order]

    # Stronger root lower bound than the single packing scan used inside
    # the search: try several packing orders plus a dynamic packing that
    # repeatedly takes the element whose co-occurrence set covers the
    # fewest still-unpacked elements.  If the bound meets the greedy
    # upper bound, that bound is optimal and no search is needed.
    root_need = need_by_count[uncovered.bit_count()]
    orders = [
        packing_order,
        elem_order,
        sorted(live, key=lambda e: (len(covering[e]),
                                     (co[e] & uncovered).bit_count())),
        sorted(live, key=lambda e: ((co[e] & uncovered).bit_count(),
                                     -len(covering[e]))),
    ]
    for order in orders:
        need = 0
        r = uncovered
        for e in order:
            if (r >> e) & 1:
                need += 1
                r &= ~co[e]
                if not r:
                    break
        if need > root_need:
            root_need = need
    need = 0
    r = uncovered
    while r:
        e_best = -1
        c_best = u + 1
        mm = r
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            c = (co[e] & r).bit_count()
            if c < c_best:
                c_best = c
                e_best = e
            mm ^= lsb
        need += 1
        r &= ~co[e_best]
    if need > root_need:
        root_need = need
    if root_need >= best:
        return forced + best

    memo = {}
    best_box = [best]

    def dfs(rem, depth, elem_pairs=elem_pairs, packing_pairs=packing_pairs,
            need_by_count=need_by_count, memo=memo, best_box=best_box):
        if not rem:
            if depth < best_box[0]:
                best_box[0] = depth
            return
        bl = best_box[0]
        if depth + 1 >= bl:
            return
        prev = memo.get(rem)
        if prev is not None and prev <= depth:
            return
        memo[rem] = depth

        # Packing bound: greedily collect uncovered elements no two of
        # which any single subset covers together; each needs its own
        # subset in any cover.
        need = 0
        r = rem
        for bit, co_mask in packing_pairs:
            if r & bit:
                need += 1
                if depth + need >= bl:
                    return
                r &= ~co_mask
                if not r:
                    break

        # Size bound from the prefix sums.
        t = need_by_count[rem.bit_count()]
        if t > need:
            need = t
            if depth + need >= bl:
                return

        # Branch on the uncovered element with fewest covering subsets:
        # the first uncovered element in the pre-sorted order.  Every
        # subset covering it is still unused, since a used subset's
        # elements are all covered already.  Try options by descending
        # newly-covered count, skipping dominated options (newly covered
        # elements a subset of an earlier option's).
        cov = None
        for bit, cov_list in elem_pairs:
            if rem & bit:
                cov = cov_list
                break
        gain_masks = [s & rem for s in cov]
        gain_masks.sort(key=int.bit_count, reverse=True)
        kept_masks = []
        for gm in gain_masks:
            for km in kept_masks:
                if gm | km == km:
                    break
            else:
                kept_masks.append(gm)
                dfs(rem ^ gm, depth + 1)
                if depth + need >= best_box[0]:
                    return

    dfs(uncovered, 0)
    return forced + best_box[0]


def solve_text(text):
    data = list(map(int, text.split()))
    if not data:
        return ""
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        try:
            u = next(it)
            m = next(it)
        except StopIteration:
            break
        masks = []
        for _ in range(m):
            try:
                k = next(it)
            except StopIteration:
                k = 0
            mask = 0
            for _ in range(k):
                try:
                    e = next(it)
                except StopIteration:
                    break
                if 0 <= e < u:
                    mask |= 1 << e
            masks.append(mask)
        out.append(str(solve_one(u, masks)))
    return "\n".join(out) + ("\n" if out else "")


def main():
    if os.path.isdir("/input"):
        names = sorted(n for n in os.listdir("/input") if n.endswith(".in"))
        if names:
            name = names[0]
            with open(os.path.join("/input", name), "r") as f:
                result = solve_text(f.read())
            os.makedirs("/output", exist_ok=True)
            out_name = name[:-3] + ".out"
            with open(os.path.join("/output", out_name), "w") as f:
                f.write(result)
            return
    sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
