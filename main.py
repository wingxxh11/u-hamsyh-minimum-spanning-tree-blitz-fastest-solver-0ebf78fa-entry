import os

# Minimum spanning tree total weight (or -1 when disconnected).
# Kruskal over edges ordered by zero-padded weight tokens (byte order equals
# numeric order for plain decimals), union-find with path halving and union
# by size. Exact integer weights throughout; no floats.

name = os.listdir('/input')[0]
toks = open('/input/' + name, 'rb').read().split()
n = int(toks[0])
us = list(map(int, toks[2::3]))
vs = list(map(int, toks[3::3]))
wt = toks[4::3]
# Weights have no leading zeros, so zero-padding every weight token to the
# same width makes byte order equal numeric order. Sorting padded tokens
# avoids parsing 100k big integers; only taken edges (<= n-1) are parsed.
ml = max(map(len, wt), default=0)
keys = [w.rjust(ml, b'0') + i.to_bytes(3, 'big') for i, w in enumerate(wt)]
keys.sort()

parent = list(range(n))
size = [1] * n


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


total = 0
taken = 0
need = n - 1
for k in keys:
    i = int.from_bytes(k[ml:])
    ru = find(us[i])
    rv = find(vs[i])
    if ru != rv:
        if size[ru] < size[rv]:
            ru, rv = rv, ru
        parent[rv] = ru
        size[ru] += size[rv]
        total += int(wt[i])
        taken += 1
        if taken == need:
            break

ans = total if taken == need else -1
open('/output/' + name[:-2] + 'out', 'w').write(str(ans))
