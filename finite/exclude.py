"""Exclude all paths shorter than the recorded witnesses through order four."""

from functools import cache

from verify import LENGTHS, bfs


@cache
def summary(rod, i, size):
    """Longest possible unmoved bottom prefix and counts of all colors."""
    prefix = len(rod) - len(rod.lstrip(bytes([i])))
    return prefix, tuple(rod.count(c) for c in range(size))


def possible(state, remaining):
    """Necessary condition for finishing in at most 'remaining' more steps."""
    size = len(state)
    prefixes, counts = zip(*(summary(r, i, size) for i, r in enumerate(state)))
    need = 2 * (size * (size - 1) - sum(prefixes)) - remaining
    if need <= 0:
        return True

    # Each pair can contribute in at most one direction.
    pair_bound = sum(
        max(counts[i][j], counts[j][i]) for i in range(size) for j in range(i)
    )
    if pair_bound < need:
        return False

    # Add the last rod i to an order of the other rods in this subset.
    best = [0] * (1 << size)
    for mask in range(1, 1 << size):
        members = [i for i in range(size) if mask & (1 << i)]
        best[mask] = max(
            best[mask ^ (1 << i)] + sum(counts[i][j] for j in members if j != i)
            for i in members
        )
    return best[-1] >= need


def reachable(n, limit):
    """Exhaust all unpruned paths of length at most limit, modulo rod naming."""
    size = n + 1
    rainbow = bytes(range(size))
    goal = tuple(bytes([i]) * n for i in range(size))
    # Index each rod by its required final color. Only the blank varies.
    for blank in range(size):
        start = tuple(b"" if i == blank else rainbow for i in range(size))
        frontier = {start}
        visited = {start}
        for depth in range(limit + 1):
            if goal in frontier:
                return True
            if depth == limit or not frontier:
                break
            new = set()
            for state in frontier:
                if not possible(state, limit - depth):
                    continue
                for i, src in enumerate(state):
                    if not src:
                        continue
                    for j, dst in enumerate(state):
                        if i == j or len(dst) >= size:
                            continue
                        rods = list(state)
                        rods[i], rods[j] = src[:-1], dst + src[-1:]
                        after = tuple(rods)
                        if after not in visited:
                            new.add(after)
                            visited.add(after)
            frontier = new
    return False


if __name__ == "__main__":
    for n, length in enumerate(LENGTHS[:4], 1):
        if n <= 3 and (length != bfs(n) or not reachable(n, length)):
            raise RuntimeError(f"n={n}: cross-check failed")
        if reachable(n, length - 1):
            raise RuntimeError(f"n={n}: found a shorter path")
        print(f"n={n}: no solution within {length - 1} moves")
