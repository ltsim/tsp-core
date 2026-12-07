# SPECIAL weight functions

A file with `EDGE_WEIGHT_TYPE: SPECIAL` says that its weights come from a
function documented somewhere other than the file. You have to supply that
function.

## Pass the function when loading

{func}`~tsplib.loaders.load`, {func}`~tsplib.loaders.read` and
{func}`~tsplib.loaders.parse` accept it as `special=`. It receives the
**coordinates** of the two nodes, not their numbers, and returns the weight.

```{doctest}
>>> import tsplib
>>> text = '''NAME: tiny
... TYPE: TSP
... DIMENSION: 3
... EDGE_WEIGHT_TYPE: SPECIAL
... EDGE_WEIGHT_FORMAT: FUNCTION
... NODE_COORD_SECTION:
... 1 0 0
... 2 3 4
... 3 6 8
... EOF'''
>>> def manhattan(start, end):
...     return abs(start[0] - end[0]) + abs(start[1] - end[1])
>>> problem = tsplib.parse(text, special=manhattan)
>>> problem.get_weight(1, 2)
7
```

Loading such a file without a function fails immediately, so you cannot load
first and assign `problem.special` afterwards. {doc}`errors` describes the
failure. On a problem that is already loaded, assigning `special` replaces the
function:

```{doctest}
>>> problem.special = lambda start, end: 10
>>> problem.get_weight(1, 2)
10
```

Changing other attributes of a loaded problem does not rebuild the weights. See
{doc}`limitations`.

Because the function gets coordinates, the file needs a `NODE_COORD_SECTION`.
Without one, `get_weight` raises `KeyError`.

Only `SPECIAL` problems call the function. With any other edge weight type, or
none, `special=` has no effect on the weights.

## When the function is called

Every `get_weight` call runs your function again, and exceptions it raises
reach the caller. Nothing is cached. `get_graph` calls it for every ordered
pair of nodes, including each node with itself, when the file has no edge data.
The result is a directed graph (see {doc}`networkx`).

If the function is slow, cache it yourself. Coordinates arrive as lists, which
`functools.lru_cache` cannot hash, so convert them to tuples first:

```{doctest}
>>> from functools import lru_cache
>>> calls = []
>>> @lru_cache(maxsize=None)
... def cached(start, end):
...     calls.append((start, end))
...     return manhattan(start, end)
>>> def special(start, end):
...     return cached(tuple(start), tuple(end))
>>> problem = tsplib.parse(text, special=special)
>>> problem.get_weight(1, 2), problem.get_weight(1, 2), len(calls)
(7, 7, 1)
```

## Calling an external service

The function can do anything that turns two coordinates into a number. This
sketch uses a routing client from your own application, `myapp.routing`, so it
does not run as written:

```python
import tsplib
from myapp import routing


def driving_distance(start, end):
    return routing.kilometers(
        {'lat': start[0], 'lng': start[1]},
        {'lat': end[0], 'lng': end[1]},
    )


problem = tsplib.load('my-hometown.tsp', special=driving_distance)
```
