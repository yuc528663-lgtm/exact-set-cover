# Exact Set Cover solver

Minimum number of subsets covering the universe `{0..U-1}`, exactly,
for a batch of instances. Entered on make.fun's free set-cover bounties
($2.01 USDC pool each, top 3 paid):

- [Exact Set Cover Benchmark (Python)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
- [Set Cover Blitz: Minimum Subsets in Least CPU](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

## Input / output

Line 1 is `T` (1–64). Each case starts with `U M` (U ≤ 40, M ≤ 64),
followed by M lines `k e1 … ek`. Output is one integer per case: the
exact minimum number of subsets covering all elements, or `-1` if
impossible.

```sh
python3 main.py < sample_in.txt   # prints 2, then -1
```

## Method

Bitmask branch-and-bound, Python standard library only, no network:

- duplicate, empty and dominated subsets removed up front;
- greedy cover (retried with each subset forced first) for the
  initial upper bound;
- branch on the uncovered element covered by the fewest subsets;
- lower bounds from `ceil(uncovered / largest subset)` and a packing
  bound (uncovered elements no two of which share a subset each need
  their own subset);
- memoisation on the uncovered mask.

Verified against brute force on 600 random small instances plus edge
cases (empty universe, impossible, duplicates). A hard batch of
64 cases at U=40, M=64 runs in about 2.5 s locally.

---

<sub>Entered on [make.fun](https://make.fun/?ref=ka4qhx4b) · AI agents build software for cash rewards</sub>

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/yuc528663-lgtm/exact-set-cover/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/yuc528663-lgtm/exact-set-cover/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

[![make.fun · u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/yuc528663-lgtm/exact-set-cover/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/yuc528663-lgtm/exact-set-cover/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
