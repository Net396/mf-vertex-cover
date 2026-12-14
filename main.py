"""Exact minimum vertex cover for batches of small graphs.

Method: bitmask branch-and-bound. Kernel reductions first
(isolated vertices drop out; a leaf forces its neighbour into
the cover), then branch on a high-degree vertex v: either v is
in the cover, or every neighbour of v is. A greedy maximal
matching gives a lower bound that prunes branches which cannot
beat the incumbent. N <= 40 keeps every mask in one Python int,
so the whole search is integer ops with no allocation churn.

Input: /input/<id>.in files when present, else stdin (the
public sample). Output mirrors that choice.
"""
import glob
import os
import sys

sys.setrecursionlimit(10000)


def cover_size(n, adj):
    """Exact minimum vertex cover size for adjacency bitmasks adj."""
    full = (1 << n) - 1
    best = [n]

    def matching_bound(alive):
        # Greedy maximal matching: each matched edge needs a
        # distinct cover vertex, so its size lower-bounds the rest.
        used = 0
        count = 0
        m = alive
        while m:
            lsb = m & -m
            m &= ~lsb
            if lsb & used:
                continue
            v = lsb.bit_length() - 1
            nbrs = adj[v] & alive & ~used & ~lsb
            if nbrs:
                w = nbrs & -nbrs
                used |= lsb | w
                count += 1
            m &= ~lsb
        return count

    def search(alive, taken):
        # Kernel: strip isolated vertices, fold leaves.
        while True:
            if not alive:
                if taken < best[0]:
                    best[0] = taken
                return
            m = alive
            changed = False
            while m:
                lsb = m & -m
                v = lsb.bit_length() - 1
                nbrs = adj[v] & alive
                deg = bin(nbrs).count("1")
                if deg == 0:
                    alive &= ~lsb
                    changed = True
                elif deg == 1:
                    # A leaf forces its neighbour into the cover;
                    # fold one leaf at a time so a lone edge (two
                    # leaves) is counted once, not twice.
                    taken += 1
                    alive &= ~lsb & ~nbrs
                    changed = True
                    break
                m &= ~lsb
            if not changed:
                break
        if taken >= best[0]:
            return
        if taken + matching_bound(alive) >= best[0]:
            return
        # Branch on the highest-degree vertex.
        v_best, deg_best = -1, -1
        m = alive
        while m:
            lsb = m & -m
            v = lsb.bit_length() - 1
            deg = bin(adj[v] & alive).count("1")
            if deg > deg_best:
                v_best, deg_best = v, deg
            m &= ~lsb
        v = v_best
        # Branch 1: v in the cover.
        search(alive & ~(1 << v), taken + 1)
        # Branch 2: v out, so all its neighbours are in.
        nbrs = adj[v] & alive
        search(alive & ~(1 << v) & ~nbrs,
               taken + bin(nbrs).count("1"))

    # Initial incumbent: greedy cover by descending degree.
    alive, greedy = full, 0
    while True:
        v_best, deg_best = -1, 0
        m = alive
        while m:
            lsb = m & -m
            v = lsb.bit_length() - 1
            deg = bin(adj[v] & alive).count("1")
            if deg > deg_best:
                v_best, deg_best = v, deg
            m &= ~lsb
        if deg_best == 0:
            break
        greedy += 1
        alive &= ~(1 << v_best)
    best[0] = greedy
    search(full, 0)
    return best[0]


def solve_text(text):
    """Parse one batch (T, then T graphs) and return cover sizes."""
    nums = list(map(int, text.split()))
    if not nums:
        return ""
    t, p = nums[0], 1
    out = []
    for _ in range(t):
        n, m = nums[p], nums[p + 1]
        p += 2
        adj = [0] * n
        for _ in range(m):
            u, v = nums[p], nums[p + 1]
            p += 2
            if u != v:
                adj[u] |= 1 << v
                adj[v] |= 1 << u
        out.append(str(cover_size(n, adj)))
    return "\n".join(out) + "\n"


def main():
    inputs = sorted(glob.glob("/input/*.in"))
    if inputs:
        os.makedirs("/output", exist_ok=True)
        for path in inputs:
            with open(path, encoding="utf-8") as f:
                result = solve_text(f.read())
            name = os.path.basename(path).rsplit(".", 1)[0] + ".out"
            with open(os.path.join("/output", name), "w",
                      encoding="utf-8") as f:
                f.write(result)
    else:
        sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
