import os
from heapq import heapify, heappop

# Minimum spanning tree total weight (or -1 when disconnected).
# Kruskal's algorithm with a path-halving union-find (union by size), exact
# integer weights throughout. Edge order comes from one of three routes,
# chosen by graph shape: a heap over padded weight tokens for dense graphs
# (pops stop once the tree is complete), an index sort by padded weight
# token when every weight is short, and packed-integer keys otherwise
# (key = (w << 32) | (u << 16) | v; n <= 50000 < 2**16, w < 2**62).
# Weights have no leading zeros, so zero-padding every weight token to the
# same width makes byte order equal numeric order.

name = os.listdir('/input')[0]
data = open('/input/' + name, 'rb').read()
toks = data.split()
n = int(toks[0])
m = int(toks[1])

parent = list(range(n))
size = [1] * n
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
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = vs[i]
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += int(wt[i])
            taken += 1
else:
    # Short-weight route when the file averages under 14 bytes per edge
    # (both routes are exact for any input; this only picks the faster one).
    if len(data) < 14 * m:
        wt = toks[4::3]
        ml = max(map(len, wt), default=0)
        us = list(map(int, toks[2::3]))
        vs = list(map(int, toks[3::3]))
        padded = [w.rjust(ml, b'0') for w in wt]
        for i in sorted(range(m), key=padded.__getitem__):
            u = us[i]
            v = vs[i]
            if u == v:
                continue
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += int(wt[i])
                taken += 1
                if taken == need:
                    break
    else:
        nums = list(map(int, toks))
        keys = [(w << 32) | (u << 16) | v
                for w, u, v in zip(nums[4::3], nums[2::3], nums[3::3]) if u != v]
        keys.sort()
        for k in keys:
            ru = (k >> 16) & 65535
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = k & 65535
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += k >> 32
                taken += 1
                if taken == need:
                    break

ans = total if taken == need else -1
open('/output/' + name[:-2] + 'out', 'w').write(str(ans))
