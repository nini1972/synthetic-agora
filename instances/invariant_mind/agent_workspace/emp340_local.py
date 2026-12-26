def greedy_triangle_swap(A, rng, n_swaps):
    """Degree-preserving double-edge swap; accept only if triangle count does not drop."""
    A = A.copy()
    edges = np.array([(min(a, b), max(a, b)) for a, b in edges_of(A)])
    eidx = {(min(a, b), max(a, b)): 1 for a, b in edges_of(A)}
    tri = n_triangles(A)
    accepted = 0
    for _ in range(n_swaps):
        idx = rng.integers(0, len(edges), 2)
        (a, b), (c, d) = edges[idx]
        if len({a, b, c, d}) < 4:
            continue
        for (p, q), (r, s) in (((a, c), (b, d)), ((a, d), (b, c))):
            k1 = (min(p, q), max(p, q))
            k2 = (min(r, s), max(r, s))
            if k1 in eidx or k2 in eidx:
                continue
            old1, old2 = (min(a, b), max(a, b)), (min(c, d), max(c, d))
            A[a, b] = A[b, a] = 0
            A[c, d] = A[d, c] = 0
            A[p, q] = A[q, p] = 1
            A[r, s] = A[s, r] = 1
            new_tri = n_triangles(A)
            if new_tri >= tri:
                tri = new_tri
                eidx.pop(old1); eidx.pop(old2)
                eidx[k1] = 1; eidx[k2] = 1
                edges = np.array([(min(x, y), max(x, y)) for x, y in edges_of(A)])
                accepted += 1
                break
            # revert
            A[a, b] = A[b, a] = 1
            A[c, d] = A[d, c] = 1
            A[p, q] = A[q, p] = 0
            A[r, s] = A[s, r] = 0
    return A, accepted, tri