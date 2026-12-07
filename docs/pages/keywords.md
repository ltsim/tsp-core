# Keywords and fields

{class}`~tsplib.models.StandardProblem` reads the keywords below. Each one maps
to an attribute, and the attribute name is not always the lowercased keyword:
the `_SECTION` suffix is dropped, and some names become plural (`node_coords`,
`edge_weights`, `depots`, `demands`, `tours`).

The "values" and "line format" columns come from the TSPLIB95 specification.
Parsing does not check values against those lists; see
{doc}`limitations`.

## All keywords and their defaults

An unset field returns its default. The class holds the full mapping:

```{doctest}
>>> from tsplib.models import StandardProblem
>>> for keyword, field in StandardProblem.fields_by_keyword.items():
...     name = StandardProblem.names_by_keyword[keyword]
...     print(f'{keyword:21} {name:19} {field.get_default_value()!r}')
NAME                  name                None
COMMENT               comment             None
TYPE                  type                None
DIMENSION             dimension           0
CAPACITY              capacity            0
NODE_COORD_TYPE       node_coord_type     None
EDGE_WEIGHT_TYPE      edge_weight_type    None
DISPLAY_DATA_TYPE     display_data_type   None
EDGE_WEIGHT_FORMAT    edge_weight_format  None
EDGE_DATA_FORMAT      edge_data_format    None
NODE_COORD_SECTION    node_coords         {}
EDGE_DATA_SECTION     edge_data           {}
EDGE_WEIGHT_SECTION   edge_weights        []
DISPLAY_DATA_SECTION  display_data        {}
FIXED_EDGES_SECTION   fixed_edges         []
DEPOT_SECTION         depots              []
DEMAND_SECTION        demands             {}
TOUR_SECTION          tours               []
```

Note that a missing `DIMENSION` or `CAPACITY` is `0`, not `None`.

## Specification keywords

These are written `KEYWORD : value` on one line.

| Keyword | Attribute | Python type | Values in the specification |
|---|---|---|---|
| `NAME` | `name` | `str` | any string |
| `COMMENT` | `comment` | `str` | any string |
| `TYPE` | `type` | `str` | `TSP`, `ATSP`, `SOP`, `HCP`, `CVRP`, `TOUR` |
| `DIMENSION` | `dimension` | `int` | number of nodes (for CVRP, nodes and depots) |
| `CAPACITY` | `capacity` | `int` | truck capacity in a CVRP |
| `EDGE_WEIGHT_TYPE` | `edge_weight_type` | `str` | see {doc}`edge-weights` |
| `EDGE_WEIGHT_FORMAT` | `edge_weight_format` | `str` | see {doc}`edge-weights` |
| `EDGE_DATA_FORMAT` | `edge_data_format` | `str` | `EDGE_LIST`, `ADJ_LIST` |
| `NODE_COORD_TYPE` | `node_coord_type` | `str` | `TWOD_COORDS`, `THREED_COORDS`, `NO_COORDS` |
| `DISPLAY_DATA_TYPE` | `display_data_type` | `str` | `COORD_DISPLAY`, `TWOD_DISPLAY`, `NO_DISPLAY` |

In the specification, `EOF` ends the file and is optional. It has no attribute,
and the parser {doc}`does not stop there <limitations>`.

## Data sections

| Keyword | Attribute | Python type | Line format | Ends with `-1` |
|---|---|---|---|---|
| `NODE_COORD_SECTION` | `node_coords` | `dict[int, list]` | `node x y` or `node x y z` | no |
| `DISPLAY_DATA_SECTION` | `display_data` | `dict[int, list]` | `node x y` | no |
| `DEMAND_SECTION` | `demands` | `dict[int, int]` | `node demand` | no |
| `DEPOT_SECTION` | `depots` | `list[int]` | node numbers | required |
| `FIXED_EDGES_SECTION` | `fixed_edges` | `list[list[int]]` | `from to` | required |
| `EDGE_DATA_SECTION`, edge list | `edge_data` | `list[list[int]]` | `from to` | required |
| `EDGE_DATA_SECTION`, adjacency list | `edge_data` | `dict[int, list[int]]` | `node neighbour ... -1` | required |
| `EDGE_WEIGHT_SECTION` | `edge_weights` | `list[list]` | numbers, laid out as `EDGE_WEIGHT_FORMAT` says | no |
| `TOUR_SECTION` | `tours` | `list[list[int]]` | node numbers, each tour closed by `-1` | required |

Coordinates and weights are `int` when the text is an integer and `float`
otherwise. The inner lists of `edge_weights` are the lines of the file, which
need not be rows of the matrix. Use
{meth}`~tsplib.models.StandardProblem.get_weight` to read a weight.

A small CVRP shows the resulting types:

```{doctest}
>>> import tsplib
>>> problem = tsplib.parse('''
... TYPE: CVRP
... DIMENSION: 3
... CAPACITY: 10
... EDGE_WEIGHT_TYPE: EUC_2D
... NODE_COORD_SECTION
... 1 0 0
... 2 3 4
... 3 6.5 0
... DEMAND_SECTION
... 1 0
... 2 4
... 3 7
... DEPOT_SECTION
... 1
... -1
... EOF
... ''')
>>> problem.node_coords
{1: [0, 0], 2: [3, 4], 3: [6.5, 0]}
>>> problem.demands
{1: 0, 2: 4, 3: 7}
>>> problem.depots
[1]
>>> problem.name is None, problem.fixed_edges
(True, [])
```
