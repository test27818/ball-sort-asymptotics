# Proof map · 证明导读

The manuscripts are in Chinese. The directory and section numbers preserve the internal numbering of the research project, so citations such as 06/01 continue to work. Historical HB identifiers refer to earlier project notes. Read the path below for the current argument, even where an intermediate draft ends with a question addressed later.

## Leading term

1. [HB-016](03/HB-016.md) bounds the number of balls moved at most three times. For its one-move case, one may repeat the same-window argument in section 3 with the two endpoint times identical. The initial-stack/final-stack pair is still unique. A ball that never moves must be an original bottom ball, and all original bottom balls have the same color.
2. [HB-021](03/HB-021.md) gives the two-pass construction and includes four Python listings. In particular it supplies the quadratic upper bound needed in the first note.

## Order of the saving

| Direction | Read in order |
|---|---|
| Upper bound on the saving | [06/01 · counting](06/01-population.txt) → [07/01 · finite losses](07/01-error.txt) → [08/08 · logarithmic factor](08/08-upper.txt) |
| Lower bound on the saving | [Top-segment lemma](06/top-segments.txt) → [06/04 · routing](06/04-routing.txt) → [06/05 · calendar](06/05-calendar.txt) → [06/06 · implementation](06/06-boundary.txt) → [07/04 §1 · cyclic correction](07/04-cycles.txt) → [08/09 · rectangles](08/09-rectangles.txt) → [08/10 · appointments](08/10-appointments.txt) → [08/11 · costs](08/11-capacity.txt) |
| Cross-checks | [08/12 · details, including the final cold-color pass](08/12-audit.txt) and [the algebra in English](../SCALE.md) |

The upper bound on the saving is a lower bound on the minimum move count. Conversely, a legal construction bounds the move count from above. The arguments use the same one-empty-stack rule throughout. The parameters in 08 supersede those of the baseline construction wherever a replacement is specified.

### Editorial corrections

- In the baseline schedule a single X round has $R_X/x=t^{2798}$ beats. The full main phase and the changeover each have $V_X/x=t^{2870}$. This distinction is reflected in 06/04 and 07/04.
- In 06/05 the $V^2$ units set aside for the closing phase are assigned over $J$ working days, with $\tau$ columns per day and $J\tau=V$. The initial permutation only changes their storage locations.
- In 06/06 the older reference to the cold-color closing cycle can be read using section 4 of 08/12. The early construction constants in 07/04 are specific to that parameter choice.

## Comparing different sizes

These later notes concern the remaining [open problem](../PROBLEM.md). They are independent of the numerical optimization of any particular schedule.

| Topic | Notes |
|---|---|
| Lifting a solution and comparing scales | [07/02](07/02-lift.txt), [10/01](10/01-forward.txt) |
| Stability and integral constraints | [10/03](10/03-stability.txt) |
| Decreasing the size | [10/05](10/05-reverse.txt), [10/07 §1](10/07-modulus.txt), [12/02](12/02-compression.txt) |
| Integer replication and short intervals | [11/01](11/01-replication.txt), [11/03](11/03-short-intervals.txt) |

For the most recent size comparison, start with 12/02. The earlier estimate in 10/07 is retained because 11/01 cites it. The publication contains section 1 of 10/07 only.

## Review priorities

Check the locality and lifetime conditions in 08/08 §§4–6, the supply of actual balls in 08/10 and the simultaneous vacancy count in 08/11. It is particularly important to distinguish an inequality valid for every optimal path from the cost of one explicit family of paths.

This is a curated research edition. It excludes superseded parameter searches, working logs and calculations whose full dependencies are outside this release.
