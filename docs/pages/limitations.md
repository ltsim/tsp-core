# Limitations

The library is a permissive reader. It checks little, so some mistakes in a
file produce wrong data without an error. The files used below are in
`archives/problems/` in the repository, not in the installed package.

## Node numbers can start at 0

{meth}`~tsplib.models.StandardProblem.get_nodes` takes the node numbers from
the first of these that is present: `NODE_COORD_SECTION`,
`DISPLAY_DATA_SECTION`, edge data (when `EDGE_DATA_FORMAT` is `EDGE_LIST` or `ADJ_LIST`),
`DEMAND_SECTION`. With none of them, the
nodes are `0` to `DIMENSION - 1`. An explicit matrix is indexed from the
smallest node number.

The tour files in the repository count from 1. So for an `EXPLICIT` problem that has only a matrix,
{meth}`~tsplib.models.StandardProblem.trace_tours` reads the wrong entries. It
may raise `IndexError`, or it may return a wrong length with no sign of
trouble. The specification gives 1950 as the optimum of `brg180`:

```{doctest}
>>> import tsplib
>>> problem = tsplib.load('archives/problems/tsp/brg180.tsp')
>>> tours = tsplib.load('archives/problems/tour/brg180.opt.tour').tours
>>> min(problem.get_nodes()), min(tours[0])
(0, 1)
>>> problem.trace_tours(tours)
[253960]
>>> problem.trace_tours([[node - 1 for node in tour] for tour in tours])
[1950]
>>> fri26 = tsplib.load('archives/problems/tsp/fri26.tsp')
>>> fri26.trace_tours(tsplib.load('archives/problems/tour/fri26.opt.tour').tours)
Traceback (most recent call last):
  ...
IndexError: ...
```

Check `min(problem.get_nodes())` before tracing a tour from another file, and
subtract 1 when it is `0`.

`trace_tours` also always adds the edge from the last node back to the first.
For a sequential ordering problem, which asks for a path, that is one edge too
many.

## Keyword splitting

The parser cuts the whole text wherever a known keyword is followed by a colon
or a line break. It does not require the keyword to start a line, or even to
start a word.

An unknown keyword is not rejected. Its line becomes part of the previous
value:

```{doctest}
>>> tsplib.parse('NAME: a\nVEHICLES: 3\nDIMENSION: 3').as_dict()
{'name': 'a\nVEHICLES: 3', 'dimension': 3}
```

If the unknown keyword ends in a known one, it is split in the middle:

```{doctest}
>>> tsplib.parse('COMMENT: x\nDISPLAY_NAME: y').as_dict()
{'name': 'y', 'comment': 'x\nDISPLAY_'}
```

A keyword inside a comment ends the comment. When a keyword occurs twice, the
last value wins, so this can also overwrite real data:

```{doctest}
>>> tsplib.parse('TYPE: TSP\nCOMMENT: set TYPE: later').as_dict()
{'comment': 'set', 'type': 'later'}
```

`EOF` does not stop the parser: keywords after it are still read. A comment
line ending in `EOF` is cut there, and everything up to the next keyword is
dropped:

```{doctest}
>>> tsplib.parse('NAME: a\nEOF\nNAME: b').as_dict()
{'name': 'b'}
>>> tsplib.parse('COMMENT: read until EOF\nmore text\nNAME: a').as_dict()
{'name': 'a', 'comment': 'read until'}
```

Text with no known keyword, including an empty string, gives an empty problem:

```{doctest}
>>> tsplib.parse('').as_dict()
{}
>>> tsplib.parse('this is not a TSPLIB file').as_dict()
{}
```

One file in the repository, `hcp/alb4000.hcp`, writes `FIXED_EDGES` instead of
`FIXED_EDGES_SECTION`. The extra lines end up in the edge data and loading
raises {class}`~tsplib.exceptions.ParsingError`.

## Nothing is validated

{meth}`~tsplib.models.Problem.validate` accepts everything. It does not compare
`DIMENSION` with the data, check keyword values, or look at coordinates:

```{doctest}
>>> problem = tsplib.parse('''
... TYPE: BANANA
... DIMENSION: 5
... NODE_COORD_SECTION
... 1 0 0
... 2 1 1 1
... ''')
>>> problem.validate() is None
True
```

The number of matrix values is not checked either. Too few may raise
`IndexError` only when a missing entry is read, and entries that do exist can
be read from the wrong place. `vrp/eil7.vrp`, `vrp/eil13.vrp` and
`vrp/eil31.vrp` declare `LOWER_DIAG_ROW` but hold as many numbers as
`LOWER_ROW` needs, so they load and return wrong weights:

```{doctest}
>>> eil7 = tsplib.load('archives/problems/vrp/eil7.vrp')
>>> sum(len(row) for row in eil7.edge_weights)  # 28 expected for 7 nodes
21
>>> eil7.get_weight(1, 1)  # from a node to itself
10
```

## The weight function is built once

The choice described in {doc}`edge-weights` is made when the problem is
created. Changing `edge_weight_type`, `edge_weight_format` or `edge_weights`
afterwards has no effect on `get_weight`. Assigning `special`, even to its
current value, builds the function again. Changes to `node_coords` are seen at
once, because distances are computed on each call.

```{doctest}
>>> problem = tsplib.parse('''
... EDGE_WEIGHT_TYPE: EUC_2D
... NODE_COORD_SECTION
... 1 0 0
... 2 1 1
... ''')
>>> problem.edge_weight_type = 'CEIL_2D'
>>> problem.get_weight(1, 2)
1
>>> problem.special = problem.special
>>> problem.get_weight(1, 2)
2
>>> problem.node_coords[2] = [3, 4]
>>> problem.get_weight(1, 2)
5
```

## Differences from the specification

- `NODE_COORD_TYPE` is stored and otherwise ignored. The number of coordinates
  comes from each line.
- The defaults the specification gives for `NODE_COORD_TYPE` (`NO_COORDS`) and
  `DISPLAY_DATA_TYPE` are not filled in. Both attributes are `None` when unset.
- `TYPE` and the other string keywords take any text. Three files in the
  repository have the type `TSP (M.~Hofmeister)`.
- `FUNCTION` is not a matrix format here. Combined with `EXPLICIT`, it makes
  loading fail.
- Matrix values may be non-integers, although the specification says explicit
  data is integral.
- The dimension line of a sequential ordering matrix is not part of
  `edge_weights`, and a saved file does not contain it. The `-1` precedence
  entries are returned as ordinary weights; the library does not interpret
  them.
- `EDGE_DATA_FORMAT` does not steer parsing. Whether `edge_data` is a list or a
  dictionary is decided from the text of the section.
- `TOUR_SECTION` is accepted with one closing `-1`, without the additional one.
- `GEO` and `XRAY1`/`XRAY2` have their own notes in {doc}`edge-weights`.

## Deprecation version of the old loaders

The `load_*` functions in {mod}`tsplib.loaders` warn that they are "Deprecated
since version 7.0.0". That number does not match this project's versioning,
which is at 0.x. Use {func}`~tsplib.loaders.load` or
{func}`~tsplib.loaders.parse`.
