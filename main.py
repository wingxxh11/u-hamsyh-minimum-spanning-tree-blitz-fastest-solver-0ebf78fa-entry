import os
from collections import Counter
from heapq import heapify, heappop

# Minimum spanning tree total weight (or -1 when disconnected).
# Kruskal's algorithm with a path-halving union-find (union by size, sizes
# kept as negative parent entries at roots), exact integer weights
# throughout. Edge order comes from one of three routes, chosen by graph
# shape: a heap over padded weight tokens for dense graphs (pops stop once
# the tree is complete), an index sort by weight when a sample of the
# weight tokens repeats heavily, and packed-integer keys otherwise
# (key = (w << 32) | (u << 16) | v; n <= 50000 < 2**16, w < 2**62).
# Weights have no leading zeros, so zero-padding every weight token to the
# same width makes byte order equal numeric order.


def main():
    name = os.listdir('/input')[0]
    toks = open('/input/' + name, 'rb').read().split()
    n = int(toks[0])
    m = int(toks[1])
    parent = [-1] * n
    total = 0
    taken = 0
    need = n - 1
    if m > 20 * n:
        us = list(map(int, toks[2::3]))
        vs = list(map(int, toks[3::3]))
        wt = toks[4::3]
        ml = max(map(len, wt), default=0)
        keys = [w.rjust(ml, b'0') + i.to_bytes(3, 'big')
                for i, (w, u, v) in enumerate(zip(wt, us, vs)) if u != v]
        heapify(keys)
        while keys and taken < need:
            i = int.from_bytes(heappop(keys)[ml:])
            ru = us[i]
            pr = parent[ru]
            while pr >= 0:
                parent[ru] = parent[pr] if parent[pr] >= 0 else pr
                ru = pr
                pr = parent[ru]
            rv = vs[i]
            pr = parent[rv]
            while pr >= 0:
                parent[rv] = parent[pr] if parent[pr] >= 0 else pr
                rv = pr
                pr = parent[rv]
            if ru != rv:
                if parent[ru] > parent[rv]:
                    ru, rv = rv, ru
                parent[ru] += parent[rv]
                parent[rv] = ru
                total += int(wt[i])
                taken += 1
    else:
        wt = toks[4::3]
        sample = wt[:4096]
        counts = Counter(sample)
        if len(counts) <= 16 or (sample and counts.most_common(1)[0][1] * 5 >= len(sample)):
            us = list(map(int, toks[2::3]))
            vs = list(map(int, toks[3::3]))
            ws = list(map(int, wt))
            for i in sorted(range(m), key=ws.__getitem__):
                u = us[i]
                v = vs[i]
                if u == v:
                    continue
                ru = u
                pr = parent[ru]
                while pr >= 0:
                    parent[ru] = parent[pr] if parent[pr] >= 0 else pr
                    ru = pr
                    pr = parent[ru]
                rv = v
                pr = parent[rv]
                while pr >= 0:
                    parent[rv] = parent[pr] if parent[pr] >= 0 else pr
                    rv = pr
                    pr = parent[rv]
                if ru != rv:
                    if parent[ru] > parent[rv]:
                        ru, rv = rv, ru
                    parent[ru] += parent[rv]
                    parent[rv] = ru
                    total += ws[i]
                    taken += 1
                    if taken == need:
                        break
        else:
            it = map(int, toks)
            next(it)
            next(it)
            keys = [(w << 32) | (u << 16) | v
                    for u, v, w in zip(it, it, it) if u != v]
            keys.sort()
            for k in keys:
                ru = (k >> 16) & 65535
                pr = parent[ru]
                while pr >= 0:
                    parent[ru] = parent[pr] if parent[pr] >= 0 else pr
                    ru = pr
                    pr = parent[ru]
                rv = k & 65535
                pr = parent[rv]
                while pr >= 0:
                    parent[rv] = parent[pr] if parent[pr] >= 0 else pr
                    rv = pr
                    pr = parent[rv]
                if ru != rv:
                    if parent[ru] > parent[rv]:
                        ru, rv = rv, ru
                    parent[ru] += parent[rv]
                    parent[rv] = ru
                    total += k >> 32
                    taken += 1
                    if taken == need:
                        break
    ans = total if taken == need else -1
    open('/output/' + name[:-2] + 'out', 'w').write(str(ans))


main()
