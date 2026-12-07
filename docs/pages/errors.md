# Errors

The library's own exceptions live in {mod}`tsplib.exceptions`. They do not
cover every failure: a file can be rejected at load time with a plain
`KeyError`, `ValueError` or `Exception`.

| Exception | Base classes | Raised by |
|---|---|---|
| {class}`~tsplib.exceptions.TsplibError` | `Exception` | nothing directly; it is the base of the other three |
| {class}`~tsplib.exceptions.ParsingError` | `TsplibError`, `ValueError` | transformers and fields reading text |
| {class}`~tsplib.exceptions.RenderingError` | `TsplibError`, `ValueError` | {class}`~tsplib.transformers.UnionT` writing a value |
| {class}`~tsplib.exceptions.ValidationError` | `TsplibError` | {meth}`IndexedCoordinatesField.validate <tsplib.fields.IndexedCoordinatesField.validate>` |

## ParsingError

{func}`~tsplib.loaders.load`, {func}`~tsplib.loaders.read` and
{func}`~tsplib.loaders.parse` raise it when the value of a known keyword cannot
be converted. The message usually starts with the field class and the keyword:

```{doctest}
>>> import tsplib
>>> tsplib.parse('DIMENSION: three')
Traceback (most recent call last):
  ...
tsplib.exceptions.ParsingError: IntegerField(DIMENSION): func transformer error: invalid literal for int() with base 10: 'three'
```

`TOUR_SECTION` is the exception among the built-in fields. Its message names
neither:

```{doctest}
>>> tsplib.parse('TOUR_SECTION\n1 2 3\n')
Traceback (most recent call last):
  ...
tsplib.exceptions.ParsingError: must terminate in "-1", not '3'
```

The prefixes come from {meth}`TsplibError.wrap <tsplib.exceptions.TsplibError.wrap>`,
which builds a new error with a message in front of the old one.
{meth}`~tsplib.exceptions.TsplibError.amend` does the same starting from an
existing `TsplibError`:

```{doctest}
>>> from tsplib.exceptions import ParsingError
>>> print(ParsingError('bad number').amend('line 3'))
line 3: bad number
```

Not all bad input raises. See {doc}`limitations` for text that is accepted and
misread.

## RenderingError

{meth}`~tsplib.models.Problem.render` (and so `str()`, `save()` and `write()`)
raises it when none of the alternatives of a union can write a value. The only
built-in union field is `EDGE_DATA_SECTION`:

```{doctest}
>>> from tsplib.models import StandardProblem
>>> StandardProblem(edge_data=5).render()
Traceback (most recent call last):
  ...
tsplib.exceptions.RenderingError: EdgeDataField(EDGE_DATA_SECTION): no transformer in the union could render the value, ...
```

`save()` renders before it opens the file, so a rendering error leaves an
existing file as it was.

A wrong value in another field is not necessarily wrapped:

```{doctest}
>>> StandardProblem(depots=5).render()
Traceback (most recent call last):
  ...
TypeError: 'int' object is not iterable
```

## ValidationError

Loading never raises it, and {meth}`~tsplib.models.Problem.validate` does
nothing. You get it only by calling the coordinate field's check yourself:

```{doctest}
>>> field = StandardProblem.fields_by_name['node_coords']
>>> field.validate({1: [0, 0, 0, 0]})
Traceback (most recent call last):
  ...
tsplib.exceptions.ValidationError: all coordinates must have the same dimensionality and it must be one of (2, 3)
```

## Load failures that are not TsplibError

A {class}`~tsplib.models.StandardProblem` builds its weight function while it is
being constructed. If the weight keywords do not allow that, loading fails and
you get no problem object. `except TsplibError` does not catch these.

An `EDGE_WEIGHT_TYPE` with no matching distance function raises `KeyError` (the
supported types are in {doc}`edge-weights`):

```{doctest}
>>> tsplib.parse('DIMENSION: 3\nEDGE_WEIGHT_TYPE: FOO')
Traceback (most recent call last):
  ...
KeyError: 'FOO'
```

`EXPLICIT` without an `EDGE_WEIGHT_FORMAT` raises `KeyError: None`:

```{doctest}
>>> tsplib.parse('DIMENSION: 3\nEDGE_WEIGHT_TYPE: EXPLICIT')
Traceback (most recent call last):
  ...
KeyError: None
```

A format that names no matrix layout fails the same way, and that includes
`FUNCTION` when the type is `EXPLICIT`:

```{doctest}
>>> tsplib.parse('DIMENSION: 3\nEDGE_WEIGHT_TYPE: EXPLICIT\nEDGE_WEIGHT_FORMAT: FUNCTION')
Traceback (most recent call last):
  ...
KeyError: 'FUNCTION'
```

An `EXPLICIT` problem with no `DIMENSION` and no node data has no nodes to
index the matrix with, and raises `ValueError`:

```{doctest}
>>> tsplib.parse('EDGE_WEIGHT_TYPE: EXPLICIT\nEDGE_WEIGHT_FORMAT: FULL_MATRIX')
Traceback (most recent call last):
  ...
ValueError: ...
```

A format with no `EDGE_WEIGHT_TYPE` also raises `KeyError: None`. Here it is the
type that is missing:

```{doctest}
>>> tsplib.parse('DIMENSION: 3\nEDGE_WEIGHT_FORMAT: FULL_MATRIX')
Traceback (most recent call last):
  ...
KeyError: None
```

`SPECIAL` without a distance function raises a bare `Exception`:

```{doctest}
>>> text = 'DIMENSION: 3\nEDGE_WEIGHT_TYPE: SPECIAL'
>>> tsplib.parse(text)
Traceback (most recent call last):
  ...
Exception: missing needed special weight function
```

You cannot load first and assign `problem.special` afterwards. Pass the function
to the loader, as described in {doc}`special`:

```{doctest}
>>> problem = tsplib.parse(text, special=lambda a, b: 1)
>>> problem.edge_weight_type
'SPECIAL'
```

## Catching load errors

A file that cannot be opened raises the usual `OSError` subclass, such as
`FileNotFoundError`. To keep going through a batch of files you did not write,
you have to catch `Exception`, because of the `SPECIAL` case:

```{doctest}
>>> failed = {}
>>> for path in ['archives/problems/tsp/gr17.tsp', 'no-such-file.tsp']:
...     try:
...         problem = tsplib.load(path)
...     except Exception as e:
...         failed[path] = type(e).__name__
>>> failed
{'no-such-file.tsp': 'FileNotFoundError'}
```

`gr17.tsp` is a sample file in the repository; it is not part of the installed
package.
