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
- Builds adjacency lists, skipping self-loops (they can never improve a
  non-negative path); parallel edges and zero weights are kept.
- Groups queries by source and deduplicates targets per source, so
  repeated query pairs cost one lookup each.
- Runs heapq Dijkstra once per distinct source and stops as soon as
  every distinct target of that source is settled (tracked with a
  `bytearray` marker).
- With many sources it reuses one distance list and resets only the
  nodes it touched; with few sources a fresh list (C-speed fill) is
  cheaper. Distances are exact Python integers, so answers past 2^53
  stay exact.
- `M = 0` takes a direct fast path.

## Local measurements

Measured on the build machine (noisy, shared CPU), in-process
`process_time`, median of 15 interleaved runs per variant:

| case | baseline A | variant B | chosen E |
| --- | ---: | ---: | ---: |
| p1-practice (13,003 nodes) | 126.2 ms | 124.2 ms | 120.1 ms |
| synthetic many-sources (~17.7k nodes, ~1k queries) | 116.4 ms | 97.0 ms | 95.5 ms |
| synthetic repeated pairs (50k queries / 25 pairs) | 246.2 ms | 236.2 ms | 233.5 ms |

All 4 public examples match the expected outputs byte for byte, as do
synthetic checks for zero-weight cycles, parallel edges, unreachable
targets, `s == t`, `M = 0`, and an exact answer of 9008000000000000
(past 2^53).
