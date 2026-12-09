from heapq import heappush, heappop
from os import listdir
from sys import argv

INF = 1 << 200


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
    # Root the searches at whichever side has fewer distinct endpoints:
    # grouping by target on the reversed graph can need far fewer runs.
    rev = len(set(nums[i + 1:i + 2 * q:2])) < len(set(nums[i:i + 2 * q:2]))
    adj = [[] for _ in range(n)]
    j = 3
    if rev:
        while j < i:
            u = nums[j]
            v = nums[j + 1]
            if u != v:
                adj[v].append((u, nums[j + 2]))
            j += 3
    else:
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
            a, b = (t, s) if rev else (s, t)
            d = groups_get(a)
            if d is None:
                groups[a] = {b: [idx]}
            else:
                lst = d.get(b)
                if lst is None:
                    d[b] = [idx]
                else:
                    lst.append(idx)
        idx += 1
    push = heappush
    pop = heappop
    # Heap entries are single ints: (distance << shift) | node.
    shift = max(1, (n - 1).bit_length())
    mask = (1 << shift) - 1
    if len(groups) >= 2 and all(len(t) == 1 for t in groups.values()):
        # One target per root: bidirectional Dijkstra per pair. The second
        # adjacency build is amortised over the pairs; a single pair keeps
        # the plain search below instead.
        radj = [[] for _ in range(n)]
        j = 3
        end = 3 + 3 * m
        if rev:
            while j < end:
                u = nums[j]
                v = nums[j + 1]
                if u != v:
                    radj[u].append((v, nums[j + 2]))
                j += 3
            fwd, bwd = radj, adj
        else:
            while j < end:
                u = nums[j]
                v = nums[j + 1]
                if u != v:
                    radj[v].append((u, nums[j + 2]))
                j += 3
            fwd, bwd = adj, radj
        dist_f = [INF] * n
        dist_b = [INF] * n
        for a, targets in groups.items():
            b, idxs = next(iter(targets.items()))
            s, t = (b, a) if rev else (a, b)
            touched_f = [s]
            touched_b = [t]
            dist_f[s] = 0
            dist_b[t] = 0
            heap_f = [s]
            heap_b = [t]
            mu = INF
            while heap_f and heap_b:
                while heap_f and (heap_f[0] >> shift) != dist_f[heap_f[0] & mask]:
                    pop(heap_f)
                while heap_b and (heap_b[0] >> shift) != dist_b[heap_b[0] & mask]:
                    pop(heap_b)
                if not heap_f or not heap_b:
                    break
                top_f = heap_f[0] >> shift
                top_b = heap_b[0] >> shift
                if top_f + top_b >= mu:
                    break
                if top_f <= top_b:
                    key = pop(heap_f)
                    u = key & mask
                    d = key >> shift
                    other = dist_b[u]
                    if other != INF and d + other < mu:
                        mu = d + other
                    for v, w in fwd[u]:
                        nd = d + w
                        dv = dist_f[v]
                        if nd < dv:
                            if dv == INF:
                                touched_f.append(v)
                            dist_f[v] = nd
                            push(heap_f, (nd << shift) | v)
                            other = dist_b[v]
                            if other != INF and nd + other < mu:
                                mu = nd + other
                else:
                    key = pop(heap_b)
                    u = key & mask
                    d = key >> shift
                    other = dist_f[u]
                    if other != INF and d + other < mu:
                        mu = d + other
                    for v, w in bwd[u]:
                        nd = d + w
                        dv = dist_b[v]
                        if nd < dv:
                            if dv == INF:
                                touched_b.append(v)
                            dist_b[v] = nd
                            push(heap_b, (nd << shift) | v)
                            other = dist_f[v]
                            if other != INF and nd + other < mu:
                                mu = nd + other
            val = -1 if mu == INF else mu
            for idx in idxs:
                ans[idx] = val
            for v in touched_f:
                dist_f[v] = INF
            for v in touched_b:
                dist_b[v] = INF
    elif len(groups) > 16:
        need = bytearray(n)
        dist = [INF] * n
        for s, targets in groups.items():
            for t in targets:
                need[t] = 1
            remaining = len(targets)
            touched = [s]
            dist[s] = 0
            heap = [s]
            while heap:
                key = pop(heap)
                u = key & mask
                d = key >> shift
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
                        push(heap, (nd << shift) | v)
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
        need = bytearray(n)
        for s, targets in groups.items():
            for t in targets:
                need[t] = 1
            remaining = len(targets)
            dist = [INF] * n
            dist[s] = 0
            heap = [s]
            while heap:
                key = pop(heap)
                u = key & mask
                d = key >> shift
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
                        push(heap, (nd << shift) | v)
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
