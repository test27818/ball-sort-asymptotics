# Excluding shorter paths through order four

Run both commands from the repository root with Python 3.11 or later.

```sh
python -B finite/verify.py
python -B finite/exclude.py
```

The first command establishes upper bounds by replay. The second excludes all solutions with lengths at most 0, 6, 16 and 30 at orders 1, 2, 3 and 4 respectively. Together these give $T(1)=1$, $T(2)=7$, $T(3)=17$ and $T(4)=31$.

## Why the pruning is sound

Use zero-based colors just for this search. Index each rod by its intended final color. For a given final assignment, all initially full rods are identical, so the starting state is determined by the initial empty rod. Trying all $n+1$ blank choices covers every assignment.

Consider a state with $B=n(n+1)$ balls. Let $a_{ij}$ count the balls of color $j$ currently on rod $i$. Let $p_i$ be the length of the bottom run of color $i$ on rod $i$, possibly zero. In any continuation to the goal, at most $P=\sum_i p_i$ current balls can remain untouched. Any ball that stays put also prevents removal of every ball below it.

For each rod record the time of the last departure of one of its current balls from its current position, counting only the first departure of each such ball. Assign time zero if no current ball leaves. Order the rods by these times, breaking ties arbitrarily. Any ball that moves exactly once in the continuation, from $i$ to $j$, must have color $j$. When it arrives, none of the original contents still on $j$ can ever be removed, because the arriving ball would block them. So $j$ strictly precedes $i$ in this order.

Consequently the number of balls moved exactly once is at most the sum of $a_{ij}$ over pairs with $j$ before $i$. A quick upper bound is $\sum_{i<j}\max(a_{ij},a_{ji})$. A sharper bound $D$ is the maximum over all orders. Choosing the last rod in each subset gives the recurrence

$$
D(\varnothing)=0,\qquad
D(U)=\max_{i\in U}\left(D(U\setminus\{i\})+\sum_{j\in U\setminus\{i\}}a_{ij}\right).
$$

Let $D$ denote the value on the full set. All remaining balls require at least two moves, so any continuation costs at least $2(B-P)-D$. Both shortcuts in [exclude.py](exclude.py) prune only when a lower bound exceeds the remaining budget.

The search advances by complete breadth-first layers, tests for the goal before pruning and keeps the first occurrence of each state. A later occurrence cannot have a larger budget. The script also checks the first three positive thresholds against unpruned BFS. No order-five or order-six exclusion is claimed here.
