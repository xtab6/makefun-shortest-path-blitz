"""Shortest Path Blitz solver.

Reads one case from /input/<id>.in, writes answers to /output/<id>.out
(standard input/output are not used by the grader).

Method: group queries by distinct source, run Dijkstra (binary heap, exact
Python ints) once per source, stop each run as soon as all of that source's
targets are settled. Identical (s, t) pairs are answered once. Distances use
stamp arrays so a new source costs O(reach), never O(N). Zero-weight edges,
parallel edges, self-loops and unreachable targets are all handled by plain
Dijkstra on the directed graph.
"""

import os
from heapq import heappush, heappop


def solve(data):
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    # ---- CSR adjacency: head[u]..head[u+1] holds u's outgoing edges ----
    head = [0] * (n + 1)
    for k in range(3, 3 + 3 * m, 3):
        head[nums[k] + 1] += 1
    for i in range(n):
        head[i + 1] += head[i]
    to = [0] * m
    wt = [0] * m
    pos = head[:n]
    for k in range(3, 3 + 3 * m, 3):
        u = nums[k]
        p = pos[u]
        pos[u] = p + 1
        to[p] = nums[k + 1]
        wt[p] = nums[k + 2]

    # ---- dedupe identical (s, t) pairs in one pass: s == t is 0 outright,
    # anything else is grouped by source for its Dijkstra run. This replaces
    # the old second loop over the unique pairs, and lets the m == 0 /
    # all-s==t cases return before any distance array is allocated. ----
    base = 3 + 3 * m
    pair_id = {}
    qpair = [0] * q
    uans = []
    by_src = {}
    for i in range(q):
        s = nums[base + 2 * i]
        t = nums[base + 2 * i + 1]
        key = s * n + t
        j = pair_id.get(key)
        if j is None:
            j = len(pair_id)
            pair_id[key] = j
            if s == t:
                uans.append(0)
            else:
                uans.append(-1)
                lst = by_src.get(s)
                if lst is None:
                    by_src[s] = [(j, t)]
                else:
                    lst.append((j, t))
        qpair[i] = j

    if m == 0 or not by_src:
        # No edges, or every query is s == t (already 0): nothing to search.
        return uans, qpair

    # ---- one Dijkstra per distinct source, stamp distances ----
    # Targets are tracked with stamp arrays (tgt_id/tgt_stamp) instead of
    # a per-source dict: answering a settled target is one array lookup,
    # with no dict build, hash, or pop per source.
    dist = [0] * n
    seen = [0] * n
    tgt_id = [-1] * n
    tgt_stamp = [0] * n
    stamp = 0
    for s, lst in by_src.items():
        stamp += 1
        for j, t in lst:
            tgt_id[t] = j
            tgt_stamp[t] = stamp
        remaining = len(lst)
        dist[s] = 0
        seen[s] = stamp
        heap = [(0, s)]
        push = heappush
        pop = heappop
        while heap and remaining:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            if tgt_stamp[u] == stamp:
                uans[tgt_id[u]] = d
                tgt_stamp[u] = 0
                remaining -= 1
                if not remaining:
                    break
            e0 = head[u]
            e1 = head[u + 1]
            for e in range(e0, e1):
                v = to[e]
                nd = d + wt[e]
                if seen[v] != stamp or nd < dist[v]:
                    dist[v] = nd
                    seen[v] = stamp
                    push(heap, (nd, v))

    return uans, qpair


def main():
    in_dir = "/input"
    in_path = None
    out_path = None
    if os.path.isdir(in_dir):
        for name in os.listdir(in_dir):
            if name.endswith(".in"):
                in_path = os.path.join(in_dir, name)
                out_path = os.path.join(
                    "/output", name[:-3] + ".out"
                )
                break
    if in_path is None:
        # Local fallback only; the grader always uses files.
        import sys

        data = sys.stdin.buffer.read()
        uans, qpair = solve(data)
        sys.stdout.write(
            "\n".join(str(uans[j]) for j in qpair) + "\n"
        )
        return
    with open(in_path, "rb") as f:
        data = f.read()
    uans, qpair = solve(data)
    os.makedirs("/output", exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(
            ("\n".join(str(uans[j]) for j in qpair) + "\n").encode()
        )


if __name__ == "__main__":
    main()
