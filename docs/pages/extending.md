# Custom fields and problems

A problem class is a list of fields. To read a keyword that
{class}`~tsplib.models.StandardProblem` does not declare, subclass it, add a
field, and pass the subclass as `problem_class` to
{func}`~tsplib.loaders.load`, {func}`~tsplib.loaders.read` or
{func}`~tsplib.loaders.parse`. {doc}`internals` explains how the pieces fit.

The examples read `archives/problems/`, which is in the repository and not in
the installed package.

## A non-standard keyword: `alb4000.hcp`

`alb4000.hcp` lists its fixed edges under `FIXED_EDGES`, while
`StandardProblem` expects `FIXED_EDGES_SECTION`. The unknown keyword and its
data are read as part of the edge data section above it, which then fails to
parse:

```{doctest}
>>> import tsplib
>>> path = 'archives/problems/hcp/alb4000.hcp'
>>> tsplib.load(path)
Traceback (most recent call last):
    ...
tsplib.exceptions.ParsingError: EdgeDataField(EDGE_DATA_SECTION): no transformer in the union could parse the text...
```

Redeclare `fixed_edges` with the keyword the file uses:

```{doctest}
>>> from tsplib import fields, models
>>> class Alb4000Problem(models.StandardProblem):
...     fixed_edges = fields.EdgeListField('FIXED_EDGES')
...
>>> problem = tsplib.load(path, problem_class=Alb4000Problem)
>>> len(problem.edge_data)
7997
>>> problem.fixed_edges
[[4000, 2142], [4000, 812]]
>>> problem.get_graph().edges[4000, 2142]
{'weight': 1, 'is_fixed': True}
```

Keeping the attribute name `fixed_edges` is what lets
{meth}`~tsplib.models.StandardProblem.get_graph` mark those edges. Rendering
also uses the new keyword, so a saved copy needs the same subclass to load:

```{doctest}
>>> text = problem.render()
>>> print(text[text.index('FIXED_EDGES'):])
FIXED_EDGES:
4000 2142
4000 812
-1
EOF
```

## Adding fields

The ready-made classes in {mod}`tsplib.fields` cover single values
({class}`~tsplib.fields.StringField`, {class}`~tsplib.fields.IntegerField`,
{class}`~tsplib.fields.FloatField`, {class}`~tsplib.fields.NumberField`) and
the standard section layouts. For another layout, give a
{class}`~tsplib.fields.TransformerField` a transformer built from the parts in
{mod}`tsplib.transformers`:

```{doctest}
>>> from tsplib import transformers
>>> window_tf = transformers.MapT(
...     key=transformers.FuncT(func=int),
...     value=transformers.ListT(value=transformers.NumberT(), size=2),
...     sep='\n',
... )
>>> class DeliveryProblem(models.StandardProblem):
...     vehicles = fields.IntegerField('VEHICLES')
...     windows = fields.TransformerField(
...         'TIME_WINDOW_SECTION', transformer=window_tf, default=dict
...     )
...
>>> text = '''NAME: demo
... VEHICLES: 3
... TIME_WINDOW_SECTION
... 1 0 100
... 2 10 50.5
... EOF'''
>>> problem = tsplib.parse(text, problem_class=DeliveryProblem)
>>> problem.vehicles, problem.windows
(3, {1: [0, 100], 2: [10, 50.5]})
>>> print(problem.render())
NAME: demo
VEHICLES: 3
TIME_WINDOW_SECTION:
1 0 100
2 10 50.5
EOF
```

Inherited fields render first, in their declared order, followed by new ones.
A redeclared field keeps its inherited position.

Choose keywords made of letters, digits and underscores. They go into a
regular expression unescaped. Do not name a field after a method such as
`load` or `render`: the field's value hides the method on instances.

## Writing a transformer

A {class}`~tsplib.transformers.Transformer` has `parse(text)` and
`render(value)`. This one stores `HH:MM` as minutes. To reuse it, return it
from `build_transformer` in a field subclass:

```{doctest}
>>> from tsplib import exceptions
>>> class ClockT(transformers.Transformer):
...     def parse(self, text):
...         try:
...             hours, minutes = map(int, text.split(':'))
...         except ValueError as e:
...             raise exceptions.ParsingError(f'not HH:MM: {text!r}') from e
...         return hours * 60 + minutes
...     def render(self, value):
...         return '{:02}:{:02}'.format(*divmod(value, 60))
...
>>> class ClockField(fields.TransformerField):
...     @classmethod
...     def build_transformer(cls):
...         return ClockT()
...
>>> class ShiftProblem(models.StandardProblem):
...     start = ClockField('SHIFT_START')
...
>>> problem = tsplib.parse('SHIFT_START: 08:30', problem_class=ShiftProblem)
>>> problem.start
510
>>> print(problem.render())
SHIFT_START: 08:30
EOF
```

Raise {class}`~tsplib.exceptions.ParsingError` for bad input.
`TransformerField` adds the field and keyword to that exception. It does not
catch other exceptions from the transformer you give it. (Inside `ListT`,
`MapT` or `UnionT`, those become `ParsingError` too.)

```{doctest}
>>> tsplib.parse('SHIFT_START: noon', problem_class=ShiftProblem)
Traceback (most recent call last):
    ...
tsplib.exceptions.ParsingError: ClockField(SHIFT_START): not HH:MM: 'noon'
```

Leave `terminal_required` at its default on
{class}`~tsplib.transformers.ListT` and
{class}`~tsplib.transformers.MapT`. With `False`, text that lacks the terminal
still loses as many trailing characters as the terminal is long.

## Defaults

An unset field returns its default. A callable default is called to produce
the value, so use `list` or `dict` for containers.

A falsy default is ignored: the constructor evaluates
`default or self.__class__.default`, so `''`, `0`, `False` or `[]` is replaced
by the field class's own default.

```{doctest}
>>> fields.StringField('A', default='').get_default_value() is None
True
>>> class FiveField(fields.IntegerField):
...     default = 5
...
>>> FiveField('A', default=0).get_default_value()
5
```

Wrap the value in a callable instead:

```{doctest}
>>> fields.StringField('A', default=str).get_default_value()
''
>>> FiveField('A', default=lambda: 0).get_default_value()
0
```

## Validation

Parsing and rendering do not validate, and
{meth}`Problem.validate <tsplib.models.Problem.validate>` is empty. To check
values, override it and call it yourself:

```{doctest}
>>> class CheckedProblem(DeliveryProblem):
...     def validate(self):
...         if self.vehicles < 1:
...             raise exceptions.ValidationError('VEHICLES must be positive')
...
>>> tsplib.parse('NAME: demo', problem_class=CheckedProblem).validate()
Traceback (most recent call last):
    ...
tsplib.exceptions.ValidationError: VEHICLES must be positive
```

## Setting an inherited field to `None`

Setting an inherited field to `None` in a subclass removes it from
`fields_by_name`, but its keyword is still recognised. The parsed value is
stored on the instance and then left out of `as_dict()` and `render()`:

```{doctest}
>>> class NoComment(models.StandardProblem):
...     comment = None
...
>>> problem = tsplib.parse('NAME: x\nCOMMENT: hi', problem_class=NoComment)
>>> problem.comment
'hi'
>>> print(problem.render())
NAME: x
EOF
```

## Without the TSP behaviour

Subclass {class}`~tsplib.models.Problem` to get parsing and rendering with only
the fields you declare. It has no weights, nodes or graph conversion, which
belong to `StandardProblem`.
