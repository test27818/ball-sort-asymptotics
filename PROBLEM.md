# A sharp asymptotic formula for one-empty-stack ball sorting

**Open problem · Combinatorics · 12 December 2026**

## The puzzle

Let $n\ge 1$ be an integer. There are $n+1$ stacks of capacity $n+1$. Initially one stack is empty and each of the other $n$ stacks contains precisely the same word $(1,2,\ldots,n+1)$, read from bottom to top. A letter denotes a ball of that color.

A move pops **one** ball from a nonempty stack and pushes it onto a different stack with an available position. The destination color is unrestricted. A solution ends with $n$ balls of one color on every stack. Every color must occur on exactly one stack, and the assignment of colors to stacks is free.

Write $T(n)$ for the minimum number of moves. All limits below are over integers, and $\ln$ denotes the natural logarithm. For $n\ge2$ define

$$
S(n)=4n^2-T(n),\qquad G(n)=n^{7009/3716}(\ln n)^{303/3716},\qquad R_n=\frac{S(n)}{G(n)}.
$$

## Main problem

Determine a sharp asymptotic formula for $T(n)$ through its first correction to $4n^2$. More precisely, find an explicit expression $A(n)$ for the saving such that

$$
T(n)=4n^2-A(n)+o(G(n)).
$$

The expression should be specified independently of $T(n)$ and of solving the original shortest-path problem at each size. The error must hold along the full sequence. An order-of-magnitude estimate alone leaves the question open.

### Subproblem — the asymptotic constant

Does there exist $c\in(0,\infty)$ such that

$$
\lim_{n\to\infty}R_n=c\,?
$$

If so, determine $c$. A proved characterization that yields certified upper and lower bounds converging to the same number would also determine it. If the limit fails to exist, identify the leading dependence on $n$ and determine $\liminf R_n$ and $\limsup R_n$.

## Current progress

This project develops arguments for $T(n)\sim4n^2$ and $S(n)=\Theta(G(n))$. The latter would bound $R_n$ above and away from zero, without implying convergence. The proofs are research drafts and welcome independent scrutiny. The problem above defines $T$ directly from the rules, so it can be studied independently of the drafts.

The [research guide](notes/README.md) maps the arguments to their source notes. The [finite instances](finite/README.md) illustrate the rules and the verification limits. A [Tauberian reduction](notes/10/01-forward.txt) in the project relates convergence to that of a single block average.

## Why the constant is difficult

The scale balances the number of balls that can finish in three moves against the space used by those that move four times. For any complete path of length $M$, let $N_j$ count physical balls moved $j$ times. Then

$$
4n^2-M=4N_0+3N_1+2N_2+N_3-\sum_{j\ge5}(j-4)N_j-4n.
$$

The term $-4n$ accounts for the fact that there are $n(n+1)$ balls. A construction saving a move on many balls must pay for all extra moves on the rest. Conversely, separate upper bounds on different parts of a path need not all be attainable on the same path.

The [integer replication draft](notes/11/01-replication.txt) gives a useful benchmark. With $m$ denoting capacity, it obtains $q$ copies of the original saving up to a lower-order cost at capacity $qm$, for fixed integer $q\ge2$. A positive constant limit would require the ratio of savings to approach $q^{7009/3716}$. Even for $q=2$ the two factors are about $2$ and $3.6965$.

## Scope and provenance

The open question was formulated in this project in December 2026. We make no claim of priority for the underlying puzzle. The issue of the coefficient is distinct from finding a winning strategy or proving reachability.
