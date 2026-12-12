# One-empty-stack ball sorting

[中文说明](README.zh-CN.md) · [Open problem](PROBLEM.md) · [Research notes](notes/README.md) · [Finite certificates](finite/README.md)

Start with $n$ identical stacks of $n+1$ different colors and one empty stack. A move transfers one top ball to any other stack with room. How many moves does an optimal solution need to finish with one monochromatic stack per color?

For $n=2$, one possible solution takes seven moves. Each column below is a stack, with the rods ordered 1, 2, 0 as in the [move file](finite/moves.txt).

~~~text
    Start             After 3 moves          After 7 moves

   3   3   ·            ·   2   ·              ·   ·   ·
   2   2   ·            ·   2   3              2   1   3
   1   1   ·            1   1   3              2   1   3
~~~

## The open question

Write $T(n)$ for the minimum move count. The project contains proof drafts for the leading term $4n^2$ and for the order of the first correction. The remaining problem is to [determine a sharp asymptotic formula](PROBLEM.md). In particular, is there a constant $c>0$ for which

$$
T(n)=4n^2-(c+o(1))\,n^{7009/3716}(\ln n)^{303/3716}?
$$

If so, what is its value? If the normalized correction oscillates, what describes it?

## What you can check

| Question | Material | Scope |
|---|---|---|
| What do legal moves look like? | [Witnesses for orders 1–6](finite/moves.txt) | Each ball is tracked separately. |
| Are the short solutions optimal? | [Search and lower bounds](finite/EXACT.md) | This release checks optimality through order 4. |
| Why is the leading coefficient 4? | [Counting](notes/03/HB-016.md) and [construction](notes/03/HB-021.md) | The two directions are presented separately. |
| Where do the exponents come from? | [Scale calculation](SCALE.md) and [proof map](notes/README.md) | The notes include both sides of the proposed order bound. |
| What is known about convergence? | [Scale comparisons](notes/README.md#comparing-different-sizes) | The comparison estimates leave a gap at fixed ratios. |

The notes are AI-assisted research drafts, principally in Chinese. Independent review is welcome. The scripts test identities, schedules and finite instances. They do not formally verify the general proofs.

## Reproduce the checks

Use Python 3.11 or later. Only the standard library is required. Run these commands from the repository root.

~~~sh
python -B finite/verify.py
python -B finite/exclude.py
python -B verify.py
python -B verify.py --full
~~~

The full run includes the slower rectangle and replication tests. The [checklist](checks/README.md) explains what each test covers. No external services or downloads are needed to run the checks.

## Contributing

For a counterexample, include the size, the starting position, the move list and the first disputed step. For a proof correction, cite the file, section and specific inequality or scheduling assumption. Please state whether an estimate applies to every legal solution or only to a particular construction.
