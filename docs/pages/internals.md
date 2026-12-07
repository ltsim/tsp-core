# How parsing works

Reading and writing go through three layers, and each handles both directions:

| Layer | Module | Job |
| --- | --- | --- |
| Transformers | {mod}`tsplib.transformers` | convert text to a value and back |
| Fields | {mod}`tsplib.fields` | bind a keyword to a conversion and a default |
| Models | {mod}`tsplib.models` | declare fields, split files, assemble output |

{doc}`extending` shows how to add to each.

## Transformers

{class}`~tsplib.transformers.FuncT` wraps a function such as `int`, and
{class}`~tsplib.transformers.NumberT` returns an `int` or a `float`.
{class}`~tsplib.transformers.ListT` and {class}`~tsplib.transformers.MapT`
split text into items and delegate each item to another transformer, so they
nest. Their separators are {class}`~tsplib.bisep.BiSep` pairs, which allow one
string for splitting and another for joining. A separator of `None` splits on
any whitespace and joins with a space.

{class}`~tsplib.transformers.UnionT` tries its transformers in order and
returns the first success, which makes the order significant.
`EDGE_DATA_SECTION` holds either an edge list or an adjacency list, and the
adjacency grammar also accepts edge-list text and misreads it:

```{doctest}
>>> from tsplib import fields
>>> text = '1 2\n3 4\n-1'
>>> fields.AdjacencyListField('X').parse(text)
{1: [2, 3, 4]}
>>> fields.EdgeDataField('X').parse(text)
[[1, 2], [3, 4]]
```

{class}`~tsplib.fields.EdgeDataField` therefore tries the edge list first.
Adjacency text fails it when a line holds more or fewer than two numbers, and
falls through to the adjacency list.

## Fields

A {class}`~tsplib.fields.Field` holds a keyword and a default, and defines
`parse` and `render`. Most are {class}`~tsplib.fields.TransformerField`
subclasses that build a transformer on first use.
{class}`~tsplib.fields.ToursField` implements both methods itself.

{class}`~tsplib.fields.MatrixField` reads one list of numbers per line, then
removes a first line that holds a single value `n` when exactly `n` lines of `n`
numbers follow. SOP files start their matrix with such a line, holding the
dimension. Rendering does not write the line back.

## Models

The `FileMeta` metaclass takes the `Field` attributes off each problem class
and collects them into `fields_by_name` and `fields_by_keyword`, merged along
the method resolution order.

### Splitting a file

{meth}`Problem.parse <tsplib.models.Problem.parse>` does not read line by line.
It builds one regular expression from the class's keywords plus `EOF`:

```python
keywords = '|'.join(cls.fields_by_keyword)
sep = r"""\s*:\s*|\s*\n"""
pattern = rf'({keywords}|EOF)(?:{sep}|(?<=EOF)\s*\Z)'
```

The whole text is split on that pattern. What lies between one match and the
next is the first keyword's value, which is stripped and given to its field.

This is why an unknown keyword raises no error of its own. It is not in the
pattern, so nothing splits there, and the line becomes part of the preceding
value:

```{doctest}
>>> import tsplib
>>> tsplib.parse('NAME: demo\nOWNER: me\nDIMENSION: 3').name
'demo\nOWNER: me'
```

A string field accepts the extra text silently; a numeric or section field may
fail with an error about its own keyword. {doc}`limitations` covers what this
means for your files.

### Defaults and rendering

An unset field has no instance attribute.
`Problem.__getattribute__` returns the field's default instead, and keeps a
default that you have modified in place:

```{doctest}
>>> problem = tsplib.parse('NAME: demo')
>>> problem.depots
[]
>>> problem.as_dict()
{'name': 'demo'}
>>> problem.depots.append(1)
>>> problem.as_dict()
{'name': 'demo', 'depots': [1]}
```

{meth}`~tsplib.models.Problem.as_dict` and
{meth}`~tsplib.models.Problem.render` omit untouched defaults. Rendering writes
fields in declaration order, not in the order of the source file, and appends
`EOF`.

### Weights and nodes

{class}`~tsplib.models.StandardProblem` builds its weight function when it is
constructed, from the matrix, your `special` function, a distance function or a
constant; {doc}`edge-weights` gives the rules.

Changing `edge_weight_type`, `edge_weight_format` or `edge_weights` afterwards
does not rebuild it; only assigning to `special` does. Distance functions,
built-in or special, look up `node_coords` on each call.

{meth}`~tsplib.models.StandardProblem.get_nodes` takes node numbers from the
first of these that is present: node coordinates, display data, edge data
(when `EDGE_DATA_FORMAT` is `EDGE_LIST` or `ADJ_LIST`), demands. With none of
them it returns `0` to `dimension - 1`.

## Static typing

The field declarations carry types for checkers only. `Field[V]` declares
`__get__` and `__set__` under `TYPE_CHECKING`, so `problem.dimension` checks as
`int`; `Problem.__getattribute__` is hidden from checkers so that misspelled
attributes are still reported. Neither is a runtime descriptor.
`StandardProblem.name` type-checks but raises `AttributeError`; to reach the
field object, use `StandardProblem.fields_by_name['name']`.
