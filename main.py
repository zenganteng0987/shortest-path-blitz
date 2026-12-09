from heapq import heappush, heappop
from os import listdir
from sys import argv

INF = 1 << 62


def main():
    if len(argv) > 2:
        inp, outp = argv[1], argv[2]
    else:
        name = listdir("/input")[0]
        inp = "/input/" + name
        outp = "/output/" + name[:-3] + ".out"
    with open(inp, "rb") as f:
        nums = list(map(int, f.read().split()))
    n, m, q = nums[0], nums[1], nums[2]
    ans = [0] * q
    i = 3 + 3 * m
    if m == 0:
        idx = 0
        while idx < q:
            ans[idx] = 0 if nums[i] == nums[i + 1] else -1
            i += 2
            idx += 1
        with open(outp, "w") as f:
            f.write("\n".join(map(str, ans)))
            f.write("\n")
        return
    adj = [[] for _ in range(n)]
    j = 3
    while j < i:
        u = nums[j]
        v = nums[j + 1]
        if u != v:
            adj[u].append((v, nums[j + 2]))
        j += 3
    groups = {}
    groups_get = groups.get
    idx = 0
    while idx < q:
        s = nums[i]
        t = nums[i + 1]
        i += 2
        if s != t:
            d = groups_get(s)
            if d is None:
                groups[s] = {t: [idx]}
            else:
                lst = d.get(t)
                if lst is None:
                    d[t] = [idx]
                else:
                    lst.append(idx)
        idx += 1
    need = bytearray(n)
    push = heappush
    pop = heappop
    if len(groups) > 16:
        dist = [INF] * n
        for s, targets in groups.items():
            for t in targets:
                need[t] = 1
            remaining = len(targets)
            touched = [s]
            dist[s] = 0
            heap = [(0, s)]
            while heap:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                if need[u]:
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    dv = dist[v]
                    if nd < dv:
                        if dv == INF:
                            touched.append(v)
                        dist[v] = nd
                        push(heap, (nd, v))
            for t, idxs in targets.items():
                d = dist[t]
                if d == INF:
                    d = -1
                for idx in idxs:
                    ans[idx] = d
                need[t] = 0
            for v in touched:
                dist[v] = INF
    else:
        for s, targets in groups.items():
            for t in targets:
                need[t] = 1
            remaining = len(targets)
            dist = [INF] * n
            dist[s] = 0
            heap = [(0, s)]
            while heap:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                if need[u]:
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd, v))
            for t, idxs in targets.items():
                d = dist[t]
                if d == INF:
                    d = -1
                for idx in idxs:
                    ans[idx] = d
                need[t] = 0
    with open(outp, "w") as f:
        f.write("\n".join(map(str, ans)) + "\n")


main()
