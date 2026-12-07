# Converting to networkx

{func}`~tsplib.models.StandardProblem.get_graph` turns a problem into a
`networkx` graph. The examples read files under `archives/problems/`, which are
in the repository, not in the installed package.

```{doctest}
>>> import networkx as nx
>>> import tsplib
>>> problem = tsplib.load('archives/problems/vrp/eil22.vrp')
>>> G = problem.get_graph()
>>> type(G).__name__, G.number_of_nodes()
('Graph', 22)
```

## What the graph carries

The graph has the problem's metadata, and each node and edge has a fixed set of
attributes:

```{doctest}
>>> G.graph
{'name': 'eil22', 'comment': '(Eilon et al, Min no of trucks: 4, Best value: 585)', 'type': 'CVRP', 'dimension': 22, 'capacity': 6000}
>>> G.nodes[1]
{'coord': [145, 215], 'display': None, 'demand': 0, 'is_depot': True}
>>> G.edges[3, 8]
{'weight': 19, 'is_fixed': False}
```

`coord`, `display` and `demand` are `None` when the file has no such data for
the node. `weight` is what `get_weight` returns, and it is 1 for every edge of
a problem that defines no weights.

`is_fixed` marks the edges listed in `FIXED_EDGES_SECTION`. On an undirected
graph the order of the two nodes does not matter:

```{doctest}
>>> linhp = tsplib.load('archives/problems/tsp/linhp318.tsp')
>>> linhp.fixed_edges
[[1, 214]]
>>> H = linhp.get_graph()
>>> H.edges[1, 214]['is_fixed'], H.edges[214, 1]['is_fixed']
(True, True)
```

## Node numbers

Graph nodes keep the numbers from `get_nodes()`. Pass `normalize=True` to
renumber them 0, 1, 2 and so on, in the same order:

```{doctest}
>>> N = problem.get_graph(normalize=True)
>>> list(N.nodes)[:3]
[0, 1, 2]
>>> N.edges[2, 7]  # nodes 3 and 8 of the file
{'weight': 19, 'is_fixed': False}
```

`get_weight` and tours still use the original numbers. See {doc}`limitations`.

## Graph or DiGraph

You get a `networkx.DiGraph` when `EDGE_WEIGHT_FORMAT` is `FULL_MATRIX` or
`EDGE_WEIGHT_TYPE` is `SPECIAL`, and a `networkx.Graph` otherwise. `TYPE` plays
no part, and the weights are not compared. `bays29` is a symmetric TSP stored as
a full matrix, so it converts to a directed graph:

```{doctest}
>>> bays = tsplib.load('archives/problems/tsp/bays29.tsp')
>>> bays.type, bays.edge_weight_format
('TSP', 'FULL_MATRIX')
>>> D = bays.get_graph()
>>> type(D).__name__, D.number_of_edges()
('DiGraph', 841)
>>> all(D[a][b]['weight'] == D[b][a]['weight'] for a, b in D.edges)
True
```

If you know the weights are symmetric, convert it:

```{doctest}
>>> U = D.to_undirected()
>>> type(U).__name__, U.number_of_edges()
('Graph', 435)
>>> U[1][2]['weight'] == bays.get_weight(1, 2)
True
```

## Self-loops

Without `EDGE_DATA_FORMAT` the graph is complete, and that includes an edge
from every node to itself:

```{doctest}
>>> gr17 = tsplib.load('archives/problems/tsp/gr17.tsp')
>>> K = gr17.get_graph()
>>> K.number_of_edges(), nx.number_of_selfloops(K)
(153, 17)
```

A self-loop's weight is whatever the matrix or distance function gives for a
node and itself. It is not always 0:

```{doctest}
>>> K.edges[0, 0]['weight']
0
>>> br17 = tsplib.load('archives/problems/atsp/br17.atsp')
>>> br17.get_weight(0, 0)
9999
>>> gr666 = tsplib.load('archives/problems/tsp/gr666.tsp')
>>> gr666.get_weight(1, 1)  # GEO
1
```

Remove them if your algorithm expects none:

```{doctest}
>>> K.remove_edges_from(list(nx.selfloop_edges(K)))
>>> K.number_of_edges()
136
```

A problem with edge data has only the edges the file lists:

```{doctest}
>>> hcp = tsplib.load('archives/problems/hcp/alb1000.hcp')
>>> S = hcp.get_graph()
>>> S.number_of_nodes(), S.number_of_edges(), nx.number_of_selfloops(S)
(1000, 1998, 0)
```

## SOP precedence markers

In a sequential ordering problem, a matrix entry of -1 is not a distance. In
the TSPLIB95 specification, the entry in row `j`, column `i` is -1 when `i` has
to come before `j`. `get_graph` does not interpret this: the markers stay in
the graph as edges with weight -1.

```{doctest}
>>> sop = tsplib.load('archives/problems/sop/ESC07.sop')
>>> P = sop.get_graph()
>>> P.edges[1, 0]['weight']  # node 0 comes before node 1
-1
```

Separate them from the real arcs before you run an algorithm on the weights:

```{doctest}
>>> markers = [(a, b) for a, b, w in P.edges(data='weight') if w == -1]
>>> before = [(b, a) for a, b in markers]  # (earlier, later)
>>> len(before), before[:3]
(22, [(0, 1), (0, 2), (0, 3)])
>>> P.remove_edges_from(markers)
```

The specification also sets the entry from the first node to the last to
"infinity". In this file that is a large number, and it stays in the graph too:

```{doctest}
>>> P.edges[0, 8]['weight']
1000000
```
