"""Exact minimum spanning tree solver for the make.fun
"Minimum Spanning Tree Blitz: Fastest Solver Wins" bounty.

Reads one case from /input/<id>.in (or argv[1], or standard input when neither
is available) and writes one line to /output/<id>.out (or argv[2], or standard
output): the exact total weight of a minimum spanning tree of the whole graph,
or -1 when the graph is not connected.

Method (exact in all cases): Kruskal's algorithm — sort the edges by weight,
take an edge when its ends lie in different components. Union-find with path
halving and union by size. All arithmetic is exact Python integers: a weight
can be up to 2**62 - 1 and the total can pass 2**63, so no float ever touches
a weight or the running total. Loops (u == v) never join components and are
dropped while packing; parallel edges are kept and the sort settles which copy
is taken. n == 1 is connected with answer 0; a graph with fewer than n - 1
usable edges, or any vertex left out of the tree, answers -1.

Speed: each edge is packed into one integer, (w << 34) | (u << 17) | v
(n <= 50,000, so each endpoint fits in 17 bits), and the sort runs over plain
ints instead of tuples. The find loop is inlined with path halving, so the
hot loop pays no function-call cost. Parsing is one C-level split of the
whole input.
"""

import os
import sys

MASK17 = (1 << 17) - 1


def solve_data(data):
    """Parse one case; return the answer string."""
    nums = list(map(int, data.split()))
    n, m = nums[0], nums[1]
    if n == 1:
        return "0"

    # Pack each non-loop edge into one int: weight in the high bits, so a
    # plain integer sort orders edges by weight.
    keys = []
    append = keys.append
    pos = 2
    for _ in range(m):
        u, v, w = nums[pos], nums[pos + 1], nums[pos + 2]
        pos += 3
        if u != v:
            append((w << 34) | (u << 17) | v)
    if len(keys) < n - 1:
        return "-1"

    keys.sort()

    parent = list(range(n))
    size = [1] * n

    total = 0
    taken = 0
    need = n - 1
    for key in keys:
        v = key & MASK17
        u = (key >> 17) & MASK17
        # Inline find with path halving for both ends.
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
            total += key >> 34
            taken += 1
            if taken == need:
                break
    if taken != need:
        return "-1"
    return str(total)


def main():
    in_path = None
    out_path = None
    if len(sys.argv) >= 3:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        in_dir = "/input"
        out_dir = "/output"
        try:
            names = [name for name in os.listdir(in_dir) if name.endswith(".in")]
        except OSError:
            names = []
        if names:
            names.sort()
            in_path = os.path.join(in_dir, names[0])
            stem = names[0][:-3]
            os.makedirs(out_dir, exist_ok=True)
            out_path = os.path.join(out_dir, stem + ".out")

    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
    else:
        data = sys.stdin.buffer.read()

    answer = solve_data(data)

    if out_path is not None:
        with open(out_path, "wb") as f:
            f.write(answer.encode() + b"\n")
    else:
        sys.stdout.write(answer + "\n")


if __name__ == "__main__":
    main()
