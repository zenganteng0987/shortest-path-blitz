# Shortest Path Blitz

[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/zenganteng0987/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/zenganteng0987/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Fast exact shortest-path solver in Python 3.13 (standard library only).
It reads the single case in `/input/<id>.in` and writes answers to
`/output/<id>.out`, one exact integer per query (`-1` if unreachable,
`0` when source equals target).

## How it works

- Parses all integers in one C-speed pass (`map(int, data.split())`).
- Roots the searches at whichever side has fewer distinct endpoints:
  when distinct targets are fewer than distinct sources it builds the
  reversed graph and groups queries by target, so asymmetric query
  sets need far fewer Dijkstra runs. Self-loops are skipped (they can
  never improve a non-negative path); parallel edges and zero weights
  are kept.
- Groups queries by root and deduplicates the other endpoint per root,
  so repeated query pairs cost one lookup each.
- When every root has exactly one target (and there are at least two
  roots, so the second adjacency build is amortised), it runs
  bidirectional Dijkstra per pair with the standard
  `top_forward + top_backward >= mu` stop rule.
- Otherwise it runs Dijkstra once per root and stops as soon as every
  target of that root is settled (tracked with a `bytearray` marker).
  With many roots it reuses one distance list and resets only the
  nodes it touched; with few roots a fresh list (C-speed fill) is
  cheaper.
- Heap entries are single ints, `(distance << shift) | node`, which
  measured faster than `(distance, node)` tuples in every local case.
  Distances are exact Python integers, so answers past 2^53 stay exact.
- `M = 0` takes a direct fast path.

## Local measurements

Measured on the build machine (noisy, shared CPU), in-process
`process_time`, median of 5 interleaved runs per variant, synthetic
held-out cases (random sparse directed graphs unless noted). V1 is the
previous submitted version (group by source, tuple heap):

| case | V1 | V2 |
| --- | ---: | ---: |
| practice-like (13,003 nodes, 120k edges, 20 queries) | 1266 ms | 286 ms |
| few targets (20k nodes, 200k edges, 200 queries, 5 targets) | 23987 ms | 875 ms |
| few sources (20k nodes, 200k edges, 2000 queries, 5 sources) | 1006 ms | 861 ms |
| single pair (50k nodes, 400k edges, 1 query) | 1039 ms | 949 ms |
| small weights 0-3 (20k nodes, 200k edges, 20 queries) | 1736 ms | 1473 ms |
| grid 150x150 (50 queries) | 1330 ms | 1136 ms |
| repeated pairs (50k queries / 25 pairs) | 1572 ms | 452 ms |

Correctness was cross-checked against V1 on 140 small random cases
(zero weights, parallel edges, unreachable targets, `s == t`, `M = 0`,
weights of 10^15 so answers pass 2^53) and on every synthetic case
above; all outputs matched byte for byte.
