# Edge weights

{meth}`~tsplib.models.StandardProblem.get_weight` takes two node numbers. The
function behind it is chosen when the problem is created, and
{doc}`is not rebuilt afterwards <limitations>`:

1. `EDGE_WEIGHT_TYPE` is `EXPLICIT`: look the value up in the matrix described
   by `EDGE_WEIGHT_FORMAT`.
2. It is `SPECIAL`: call your function (see {doc}`special`).
3. It is any other value: use the distance function of that name on the node
   coordinates.
4. Neither the type nor the format is set: every weight is `1`.

A type that is not listed here, or a format with no type, makes loading fail;
see {doc}`errors`.

The files used below are in `archives/problems/` in the repository, not in the
installed package.

## Distance functions

{data}`tsplib.distances.TYPES` holds one function for every type in the
specification except `EXPLICIT` and `SPECIAL`:

```{doctest}
>>> from tsplib import distances
>>> list(distances.TYPES)
['EUC_2D', 'EUC_3D', 'MAX_2D', 'MAX_3D', 'MAN_2D', 'MAN_3D', 'CEIL_2D', 'GEO', 'ATT', 'XRAY1', 'XRAY2']
```

Below, `dx`, `dy` and `dz` are the absolute coordinate differences and
`nint(v)` is `int(v + 0.5)`. The 2D and 3D variants share a function, which
uses however many coordinates the nodes have.

| `EDGE_WEIGHT_TYPE` | Weight |
|---|---|
| `EUC_2D`, `EUC_3D` | `nint(sqrt(dx² + dy² + dz²))` |
| `CEIL_2D` | `ceil(sqrt(dx² + dy²))` |
| `MAN_2D`, `MAN_3D` | `nint(dx + dy + dz)` |
| `MAX_2D`, `MAX_3D` | `nint(max(dx, dy, dz))` |
| `ATT` | `r = sqrt((dx² + dy²) / 10)`, `t = nint(r)`; `t + 1` if `t < r`, else `t` |
| `GEO` | see [below](#geo) |
| `XRAY1`, `XRAY2` | see [below](#xray1-and-xray2) |

The specification gives the lengths of the "canonical" tours 1, 2, ..., n as a
check: 221440 for `pcb442` (`EUC_2D`), 423710 for `gr666` (`GEO`) and 309636
for `att532` (`ATT`). All three match:

```{doctest}
>>> import tsplib
>>> for name in ('pcb442', 'gr666', 'att532'):
...     problem = tsplib.load(f'archives/problems/tsp/{name}.tsp')
...     print(name, problem.trace_canonical_tour())
pcb442 221440
gr666 423710
att532 309636
```

## GEO

Coordinates are latitude and longitude written `DDD.MM`: degrees before the
point, minutes after it. Each value `v` is converted to radians with

```text
deg = int(v)                      # truncated toward zero
rad = radians(deg + 5 * (v - deg) / 3)
```

and the distance between two points is

```text
q1 = cos(lon_i - lon_j)
q2 = cos(lat_i - lat_j)
q3 = cos(lat_i + lat_j)
d  = int(6378.388 * acos(0.5 * ((1 + q1) * q2 - (1 - q1) * q3)) + 1)
```

The result is in kilometres. Because of the final `+ 1`, the weight from a node
to itself is `1`, not `0`.

The specification's C code reads `deg = nint(v)`. The library truncates, and
truncation is what reproduces the published lengths: the optimal `gr666` tour
comes to 294358, the value in the specification's table, which rounding the
degrees does not give.

```{doctest}
>>> problem = tsplib.load('archives/problems/tsp/gr666.tsp')
>>> optimum = tsplib.load('archives/problems/tour/gr666.opt.tour')
>>> problem.trace_tours(optimum.tours)
[294358]
>>> problem.get_weight(1, 1)
1
```

There is a second, smaller difference. The specification sets `PI = 3.141592`;
the library uses Python's `math.pi`. Some single edges differ by 1 km as a
result (258 of the 221445 node pairs in `gr666`), although the two tour lengths
above come out the same with either constant. If you compare individual
weights with a C implementation, expect this.

## XRAY1 and XRAY2

Both need three coordinates. The first is an angle that wraps around at 360:

```text
dx = min(dx, |dx - 360|)
d  = nint(100 * max(dx / sx, dy / sy, dz / sz))
```

| Type | `sx` | `sy` | `sz` |
|---|---|---|---|
| `XRAY1` | 1.0 | 1.0 | 1.0 |
| `XRAY2` | 1.25 | 1.5 | 1.15 |

The factor of 100 is the specification's proposal for getting integer
distances. The original Fortran routines (`deq.f` and `duneq.f`, in
`archives/etc/xray/src/`) return the unscaled value, so their results are not
comparable with these. The `XRAY2` motor speeds come from `duneq.f`; the
specification text does not list them.

The specification also gives canonical lengths for `xray14012`: 15429219 with
`XRAY1` and 12943294 with `XRAY2`. The two copies of that problem in the
repository give 15429419 and 12943295. Their coordinates are rounded to five
decimals, fewer than in the specification's listing; whether that explains the
gap has not been checked.

## Explicit matrices

With `EXPLICIT`, `EDGE_WEIGHT_FORMAT` names the order of the numbers in
`EDGE_WEIGHT_SECTION`. Line breaks carry no meaning, with one exception
described in {doc}`limitations`. For a problem with `n` nodes:

| `EDGE_WEIGHT_FORMAT` | Numbers | Order |
|---|---|---|
| `FULL_MATRIX` | n² | every row, left to right |
| `UPPER_ROW` | n(n-1)/2 | upper triangle by rows, no diagonal |
| `LOWER_ROW` | n(n-1)/2 | lower triangle by rows, no diagonal |
| `UPPER_DIAG_ROW` | n(n+1)/2 | upper triangle by rows, with diagonal |
| `LOWER_DIAG_ROW` | n(n+1)/2 | lower triangle by rows, with diagonal |
| `UPPER_COL` | n(n-1)/2 | upper triangle by columns, no diagonal |
| `LOWER_COL` | n(n-1)/2 | lower triangle by columns, no diagonal |
| `UPPER_DIAG_COL` | n(n+1)/2 | upper triangle by columns, with diagonal |
| `LOWER_DIAG_COL` | n(n+1)/2 | lower triangle by columns, with diagonal |

Triangular formats are symmetric, and those without a diagonal return `0` from
a node to itself.

These nine are the keys of `tsplib.matrix.TYPES`:

```{doctest}
>>> from tsplib import matrix
>>> list(matrix.TYPES)
['FULL_MATRIX', 'UPPER_DIAG_ROW', 'UPPER_ROW', 'LOWER_DIAG_ROW', 'LOWER_ROW', 'UPPER_DIAG_COL', 'UPPER_COL', 'LOWER_DIAG_COL', 'LOWER_COL']
>>> upper = matrix.TYPES['UPPER_ROW']([12, 13, 23], 3, min_index=1)
>>> upper[1, 2], upper[3, 1], upper[2, 2]
(12, 13, 0)
```

The specification has a tenth value, `FUNCTION`, for weights computed from a
function. Some files set it next to a distance type (`burma14` does), and it is
then ignored.

Which node numbers index the matrix depends on the rest of the file; see
{doc}`limitations`.
