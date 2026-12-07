# Quickstart

The examples read files under `archives/problems/`, which are in the
repository, not in the installed package. See {doc}`installation` to get the
library.

## Load a problem

{func}`~tsplib.loaders.load` takes a path, {func}`~tsplib.loaders.read` a
file-like object and {func}`~tsplib.loaders.parse` a string. All three return a
{class}`~tsplib.models.StandardProblem`.

```{doctest}
>>> import tsplib
>>> problem = tsplib.load('archives/problems/tsp/gr17.tsp')
>>> with open('archives/problems/tsp/gr17.tsp') as f:
...     same = tsplib.read(f)
>>> with open('archives/problems/tsp/gr17.tsp') as f:
...     text = f.read()
>>> also_same = tsplib.parse(text)
>>> problem.render() == same.render() == also_same.render()
True
```

A file with `EDGE_WEIGHT_TYPE: SPECIAL` also needs a weight function when it is
loaded. See {doc}`special`.

## Read values

Each keyword has an attribute. Many are the keyword in lowercase, but section
names differ: `EDGE_WEIGHT_SECTION` is `edge_weights`. {doc}`keywords` lists
them all.

```{doctest}
>>> problem.name
'gr17'
>>> problem.edge_weight_format
'LOWER_DIAG_ROW'
>>> problem.edge_weights[:2]
[[0, 633, 0, 257, 390, 0, 91, 661, 228, 0, 412, 227], [169, 383, 0, 150, 488, 112, 120, 267, 0, 80, 572, 196]]
```

The rows of `edge_weights` are the lines of the file, not the rows of the
matrix. Use `get_weight` (below) to look up a weight.

`as_name_dict()` and `as_keyword_dict()` return the data keyed by attribute
name or by keyword. Fields the file never set are left out.

```{doctest}
>>> list(problem.as_name_dict())
['name', 'comment', 'type', 'dimension', 'edge_weight_type', 'edge_weight_format', 'edge_weights']
>>> list(problem.as_keyword_dict())
['NAME', 'COMMENT', 'TYPE', 'DIMENSION', 'EDGE_WEIGHT_TYPE', 'EDGE_WEIGHT_FORMAT', 'EDGE_WEIGHT_SECTION']
```

The parser does not reject unknown keywords. Check {doc}`limitations` before
you load files that may contain them.

## Nodes, edges and weights

{func}`~tsplib.models.StandardProblem.get_nodes` and
{func}`~tsplib.models.StandardProblem.get_edges` work however the file
describes the graph. A problem without `EDGE_DATA_FORMAT` has every ordered
pair of nodes as an edge, including each node with itself.

```{doctest}
>>> list(problem.get_nodes())
[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]
>>> edges = list(problem.get_edges())
>>> len(edges), edges[:3]
(289, [(0, 0), (0, 1), (0, 2)])
```

The nodes of `gr17` start at 0, while those of files with
coordinates, such as `vrp/eil22.vrp`, start at 1.
{doc}`limitations` explains the numbering.

{func}`~tsplib.models.StandardProblem.get_weight` takes two node numbers,
whether the weights are listed in the file or computed from coordinates:

```{doctest}
>>> problem.get_weight(0, 1)
633
>>> vrp = tsplib.load('archives/problems/vrp/eil22.vrp')
>>> vrp.edge_weight_type
'EUC_2D'
>>> vrp.node_coords[3], vrp.node_coords[8]
([159, 261], [161, 242])
>>> vrp.get_weight(3, 8)
19
```

{doc}`edge-weights` covers the weight types and matrix formats.

## Ask about the problem

These methods return booleans:

| Method | True when |
| --- | --- |
| {func}`~tsplib.models.StandardProblem.is_explicit` | `EDGE_WEIGHT_TYPE` is `EXPLICIT` |
| {func}`~tsplib.models.StandardProblem.is_full_matrix` | `EDGE_WEIGHT_FORMAT` is `FULL_MATRIX` |
| {func}`~tsplib.models.StandardProblem.is_weighted` | `EDGE_WEIGHT_TYPE` or `EDGE_WEIGHT_FORMAT` is set |
| {func}`~tsplib.models.StandardProblem.is_special` | `EDGE_WEIGHT_TYPE` is `SPECIAL` |
| {func}`~tsplib.models.StandardProblem.is_complete` | `EDGE_DATA_FORMAT` is not set |
| {func}`~tsplib.models.StandardProblem.is_symmetric` | the problem is neither a full matrix nor special |
| {func}`~tsplib.models.StandardProblem.is_depictable` | there is display data, or there are node coordinates and `DISPLAY_DATA_TYPE` is not `NO_DISPLAY` |

`is_symmetric()` returning `False` does not prove that the weights are
asymmetric. It only means they may be.

## Trace tours

Tours are in `TOUR_SECTION`, often in a separate `.opt.tour` file, which loads
like any other file:

```{doctest}
>>> opt = tsplib.load('archives/problems/tour/gr666.opt.tour')
>>> opt.type, len(opt.tours), len(opt.tours[0])
('TOUR', 1, 666)
```

{func}`~tsplib.models.StandardProblem.trace_tours` returns one total weight per
tour, including the edge from the last node back to the first.

```{doctest}
>>> gr666 = tsplib.load('archives/problems/tsp/gr666.tsp')
>>> gr666.trace_tours(opt.tours)
[294358]
```

{func}`~tsplib.models.StandardProblem.trace_canonical_tour` visits the nodes in
the order `get_nodes()` gives them, which is handy in tests:

```{doctest}
>>> gr666.trace_canonical_tour()
423710
```

Tracing a tour against a problem that numbers its nodes from 0 can fail or
give a wrong total. Read {doc}`limitations` first.

## Render and save

{func}`~tsplib.models.Problem.render` returns the problem as TSPLIB text, and
so does `str(problem)`:

```{doctest}
>>> print(problem.render())
NAME: gr17
COMMENT: 17-city problem (Groetschel)
TYPE: TSP
DIMENSION: 17
EDGE_WEIGHT_TYPE: EXPLICIT
EDGE_WEIGHT_FORMAT: LOWER_DIAG_ROW
EDGE_WEIGHT_SECTION:
0 633 0 257 390 0 91 661 228 0 412 227
...
236 390 238 301 55 96 153 336 0
EOF
>>> str(problem) == problem.render()
True
```

{func}`~tsplib.models.Problem.save` writes to a path and
{func}`~tsplib.models.Problem.write` to a file-like object:

```{doctest}
>>> import io, os, tempfile
>>> with tempfile.TemporaryDirectory() as folder:
...     path = os.path.join(folder, 'copy.tsp')
...     problem.save(path)
...     copy = tsplib.load(path)
>>> copy.as_name_dict() == problem.as_name_dict()
True
>>> buffer = io.StringIO()
>>> problem.write(buffer)
>>> buffer.getvalue() == problem.render()
True
```

To work with the problem as a graph, continue with {doc}`networkx`.
