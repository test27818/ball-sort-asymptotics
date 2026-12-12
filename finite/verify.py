"""Replay the six move certificates and find the first three minima by BFS."""

from collections import Counter, deque
from pathlib import Path

LENGTHS = (1, 7, 17, 31, 49, 72)


def certificates(path):
    records = path.read_text(encoding="ascii").strip().split("\n\n")
    if len(records) != len(LENGTHS):
        raise ValueError("Expected one block for each n from 1 through 6")
    for n, (record, length) in enumerate(zip(records, LENGTHS), 1):
        label, *moves = record.split()
        if label != f"[{n}]" or len(moves) != length:
            raise ValueError(f"Wrong header or move count in block {n}")
        yield n, moves


def replay(n, moves):
    size = n + 1
    # (source rod, original color) uniquely identifies a physical ball.
    rods = [[]] + [
        [(source, color) for color in range(1, size + 1)]
        for source in range(1, size)
    ]
    initial = Counter(ball for rod in rods for ball in rod)
    for step, token in enumerate(moves, 1):
        where = f"n={n}, step {step}, move {token!r}"
        if len(token) != 3 or not token.isascii() or not token.isdigit():
            raise ValueError(f"{where}: expected three digits")
        src, dst, color = map(int, token)
        if not (src < size and dst < size and src != dst):
            raise ValueError(f"{where}: invalid rod indices")
        if not rods[src] or len(rods[dst]) >= size:
            raise ValueError(f"{where}: empty source or full destination")
        if rods[src][-1][1] != color:
            raise ValueError(f"{where}: wrong top color")
        rods[dst].append(rods[src].pop())

    if Counter(ball for rod in rods for ball in rod) != initial:
        raise ValueError(f"n={n}: physical ball inventory changed")
    expected = sorted([c] * n for c in range(1, size + 1))
    actual = sorted([color for _, color in rod] for rod in rods)
    if actual != expected:
        raise ValueError(f"n={n}: invalid terminal position")


def bfs(n):
    size = n + 1
    rainbow = bytes(range(1, size + 1))
    start = (b"",) + (rainbow,) * n
    goal = tuple(bytes([c]) * n for c in range(1, size + 1))
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        state, depth = queue.popleft()
        if state == goal:
            return depth
        for i, src in enumerate(state):
            if not src:
                continue
            for j, dst in enumerate(state):
                if i == j or len(dst) == size:
                    continue
                updated = list(state)
                updated[i], updated[j] = src[:-1], dst + src[-1:]
                # Rod permutations preserve the move relation and the goal.
                key = tuple(sorted(updated))
                if key not in seen:
                    seen.add(key)
                    queue.append((key, depth + 1))
    raise ValueError(f"n={n}: no solution")


def main():
    for n, moves in certificates(Path(__file__).with_name("moves.txt")):
        replay(n, moves)
        if n <= 3:
            optimum = bfs(n)
            if optimum != len(moves):
                raise ValueError(f"n={n}: BFS gives {optimum}")
            print(f"n={n}: T(n) = {optimum} (replay and exhaustive BFS)")
        else:
            print(f"n={n}: T(n) <= {len(moves)} (replay only)")


if __name__ == "__main__":
    main()
