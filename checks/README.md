# Verification checklist

From the repository root run `python -B verify.py` or `python -B verify.py --full` with Python 3.11+. The driver starts each script in its own directory with assertions enabled. The standard library is sufficient.

| Script | Tests | Run |
|---|---|---|
| [finite/verify.py](../finite/verify.py) | Legal trajectories for six sizes and breadth-first search through order 3 | Default |
| [finite/exclude.py](../finite/exclude.py) | Excludes shorter solutions through order 4 | Default |
| [check_bounds.py](check_bounds.py) | Rational inequalities at the critical power scales | Default |
| [check_fine.py](check_fine.py) | Error estimates, cycle corrections and meshes | Default |
| [check_interfaces.py](check_interfaces.py) | Pairings, queue stress and flow conservation | Default |
| [check_lift.py](check_lift.py) | Lifting example paths from order 6 | Default |
| [check_schedule.py](check_schedule.py) | Slices, calendar divisibility and exceptional costs in the baseline construction | Default |
| [check_theta.py](check_theta.py) | Rational coefficients, appointment windows and rectangular tables | Default |
| [verify_short.py](verify_short.py) | All 11,464 endpoint matchings through six intervals and additional schedules | Default |
| [replay_rectangles.py](replay_rectangles.py) | Individual moves on six isolated four-move rectangles | Full |
| [verify_replication.py](verify_replication.py) | Five full-board layouts for integer replication | Full |
| [verify_transfer.py](verify_transfer.py) | Six complete size changes, including order 575 to 719 | Full |

For the replication tests, two cases expand every cut permutation into legal top moves. The other cases check the inventory and capacity of each permutation as a single operation. The proof of its asymptotic cost uses the [top-segment lemma](../notes/06/top-segments.txt). The transfer tests group consecutive moves between the same two rods when possible. Each grouped move reverses the transferred stack segment.

A passing run authenticates the finite computations only. In particular, the rectangle tests do not assemble the entire asymptotic construction on a single board. None of the programs establishes convergence of the normalized saving.
