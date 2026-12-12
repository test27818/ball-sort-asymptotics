# Why the two exponents share a denominator

This is a guide to the arithmetic of the proof drafts. It does not replace their combinatorial estimates.

## Counting the saving

There are $n(n+1)$ balls. A ball that moves three times saves one move against a budget of four moves per ball. A ball moved five times costs one extra move. The [exact accounting identity](PROBLEM.md#why-the-constant-is-difficult) also includes the less frequent shorter paths. The difference between $4n(n+1)$ and $4n^2$ matters for exact identities but vanishes on the proposed correction scale.

The upper-bound argument first isolates a large family of three-move balls and then bounds how many four-move balls can use the relevant intermediate positions. Two constraints govern the critical sizes. One comes from total simultaneous storage. The other comes from the order in which stack tops can be used.

## The scale calculation

Use $N=n+1$, $L=\ln N$, and $\ell=\ln L$. Write $X$ for the size of the selected family and $r=2L-\ln X$. The parameter $f$ records the logarithmic reduction in the total cost of observing final placements in that family. See [08, section 7](notes/08/08-upper.txt) for the inequalities, slack variables and the cost of selecting a family.

To read off the central scale, set aside the bounded errors and set the slack variables to zero. This gives the following two linear equations.

$$
\begin{aligned}
47r-9f&=\tfrac92 L-\tfrac32\ell,\\
16r+76f&=9L-21\ell.
\end{aligned}
$$

The determinant is $47\cdot76+9\cdot16=3716$. Solving yields

$$
r=\frac{423L-303\ell}{3716},\qquad
f=\frac{351L-963\ell}{3716}.
$$

In particular, $X=\exp(2L-r)$ has the scale $N^{7009/3716}(\ln N)^{303/3716}$. Replacing $N$ by $n$ changes this by a factor tending to one.

## What a sharp answer would add

An additive uncertainty of $O(1)$ in $r$ leaves a multiplicative uncertainty of $\exp(O(1))$ in $X$. Also, $X$ counts a selected family, whereas the net saving includes other families and the excess cost of every longer path. The equation for the central scale cannot by itself give a numerical value for the limit.

For instance, the two sequences $G(n)$ and $G(n)(1+\tfrac1{10}\sin(\ln\ln n))$ have the same order. Only the first has a convergent ratio to $G(n)$. These are illustrations of the logical gap, not candidate solutions fitted to the puzzle.

The [construction](notes/08/09-rectangles.txt) uses several overlapping groups of colors to realize the same scales. The [checks](checks/README.md) include exact rational substitutions on both sides.
