"""Fields bind a TSPLIB keyword to a transformer and a default value."""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, Generic, TypeVar, cast, overload

from typing_extensions import override

from . import exceptions
from . import transformers as T

if TYPE_CHECKING:
    from collections.abc import Iterable

    from typing_extensions import Self

_V = TypeVar('_V')

__all__ = [
    'AdjacencyListField',
    'DemandsField',
    'DepotsField',
    'EdgeDataField',
    'EdgeListField',
    'Field',
    'FloatField',
    'IndexedCoordinatesField',
    'IntegerField',
    'MatrixField',
    'NumberField',
    'StringField',
    'ToursField',
    'TransformerField',
]


class Field(Generic[_V]):
    """Contains base functionality for all fields.

    The default value can be a callable, in which case it is invoked for each
    call to :func:`get_default_value`. The default can be set on an instance
    or as a class attribute, but the class attribute is only checked when the
    field is initially created.

    :param str keyword: keyword (typically all caps)
    :param default: a default value or callable that will return a default
    """

    default: Any = None

    if TYPE_CHECKING:
        # For type checkers only. At runtime ``models.FileMeta`` removes the
        # fields from the class, so there is no descriptor: instance access
        # yields the parsed value, and these two methods describe that.
        @overload
        def __get__(self, obj: None, owner: type) -> Self: ...
        @overload
        def __get__(self, obj: object, owner: type) -> _V: ...
        def __get__(self, obj: object, owner: type) -> Any:
            """Return the field on the class, the value on an instance."""

        def __set__(self, obj: object, value: _V) -> None:
            """Accept only values of the field type."""

    def __init__(self, keyword: str, *, default: Any = None) -> None:
        """Bind the field to a keyword."""
        self.keyword = keyword
        self.default = default or self.__class__.default

    @override
    def __repr__(self) -> str:
        """Show the class and keyword."""
        return f'<{self.__class__.__qualname__}({self.keyword!r})>'

    def get_default_value(self) -> Any:
        """Return the default value.

        Callables are called for a default value to return each time.

        :return: the default value
        :rtype: Any
        """
        if callable(self.default):
            return self.default()
        return self.default

    def parse(self, text: str) -> _V:
        """Convert text into a value.

        This must be implemented in a subclass.

        :param str text:
        :return: a value
        """
        raise NotImplementedError

    def render(self, value: _V) -> str:
        """Convert a value into text.

        This must be implemented in a subclass.

        :param value: a value
        :return: text
        :rtype: str
        """
        raise NotImplementedError

    def validate(self, value: _V) -> None:
        """Validate a value.

        Raise an exception if the value fails validation.

        The default implementation does nothing.

        :param value: a value
        :raises Exception: if the value does not pass validation
        """


class TransformerField(Field[_V]):
    """Field that delegates to a :class:`~tsplib.transformers.Transformer`.

    :param str keyword: keyword
    :param callable transformer: transformer to use
    """

    _tf: T.Transformer[Any] | None

    def __init__(
        self,
        keyword: str,
        *,
        transformer: T.Transformer[Any] | None = None,
        **kwargs: Any,
    ) -> None:
        """Bind the field to a keyword and an optional transformer."""
        super().__init__(keyword, **kwargs)
        self.tf = transformer

    @classmethod
    def build_transformer(cls) -> T.Transformer[Any]:
        """Construct an appropriate transformer for the field.

        :return: transformer
        :rtype: :class:`~tsplib.transformers.Transformer`
        """
        return T.Transformer()

    @property
    def tf(self) -> T.Transformer[Any]:
        """Transformer, built on first use."""
        if self._tf is None:
            self._tf = self.build_transformer()
        return self._tf

    @tf.setter
    def tf(self, value: T.Transformer[Any] | None) -> None:
        self._tf = value

    @override
    def parse(self, text: str) -> _V:
        """Parse the text into a value using the transformer.

        :param str text: text to parse
        :return: value
        """
        try:
            return cast('_V', self.tf.parse(text))
        except exceptions.ParsingError as e:
            context = f'{self.__class__.__qualname__}({self.keyword})'
            raise exceptions.ParsingError.wrap(e, context) from e

    @override
    def render(self, value: _V) -> str:
        """Render the value into text using the transformer.

        :param str text: value to render
        :return: text
        """
        try:
            return self.tf.render(value)
        except exceptions.RenderingError as e:
            context = f'{self.__class__.__qualname__}({self.keyword})'
            raise exceptions.RenderingError.wrap(e, context) from e

    @override
    def validate(self, value: _V) -> None:
        """Validate the value using the transformer.

        :param str text: value to validate
        """
        return self.tf.validate(value)


class StringField(TransformerField[str | None]):
    """Simple string field."""

    @classmethod
    @override
    def build_transformer(cls) -> T.Transformer[Any]:
        """Build the transformer for this field."""
        return T.FuncT(func=str)


class IntegerField(TransformerField[int]):
    """Simple integer field."""

    default = 0

    @classmethod
    @override
    def build_transformer(cls) -> T.Transformer[Any]:
        """Build the transformer for this field."""
        return T.FuncT(func=int)


class FloatField(TransformerField[float]):
    """Simple float field."""

    default = 0.0

    @classmethod
    @override
    def build_transformer(cls) -> T.Transformer[Any]:
        """Build the transformer for this field."""
        return T.FuncT(func=float)


class NumberField(TransformerField[float]):
    """Number field, supporting ints and floats."""

    default = 0

    @classmethod
    @override
    def build_transformer(cls) -> T.Transformer[Any]:
        """Build the transformer for this field."""
        return T.NumberT()


class IndexedCoordinatesField(TransformerField[dict[int, Sequence[float]]]):
    """Field for coordinates by index.

    When given, ``dimensions`` stipulates the possible valid dimensionalities
    for the coordinates. For exapmle, ``dimensions=(2, 3)`` indicates the
    coordinates are either all 2d or all 3d, whereas ``dimensions=2`` indicates
    all coordinates must be 2d. The check is only enforced during validation.

    :param dimensions: one or more valid dimensionalities
    """

    default = dict

    def __init__(
        self,
        *args: Any,
        dimensions: int | Iterable[int] | None = None,
        **kwargs: Any,
    ) -> None:
        """Remember the allowed dimensionalities."""
        super().__init__(*args, **kwargs)
        self.dimensions = self._tuplize(dimensions)

    @staticmethod
    def _tuplize(
        dimensions: int | Iterable[int] | None,
    ) -> tuple[int, ...] | None:
        # helper to accept either a tuple, a single value, or None
        try:
            return tuple(iter(cast('Iterable[int]', dimensions)))
        except Exception:  # noqa: BLE001 anything not iterable is one value
            return (cast('int', dimensions),) if bool(dimensions) else None

    @classmethod
    @override
    def build_transformer(cls) -> T.Transformer[Any]:
        """Build the transformer for this field."""
        key = T.FuncT(func=int)
        value = T.ListT(value=T.NumberT())
        return T.MapT(key=key, value=value, sep='\n')

    @override
    def validate(self, value: dict[int, Sequence[float]]) -> None:
        """Check that the coordinates have an allowed dimensionality."""
        super().validate(value)
        cards = {len(coord) for coord in value.values()}
        if bool(self.dimensions) and cards not in (
            {dim} for dim in self.dimensions
        ):
            error = (
                'all coordinates must have the same dimensionality '
                f'and it must be one of {self.dimensions}'
            )
            raise exceptions.ValidationError(error)


class AdjacencyListField(TransformerField[dict[int, Sequence[int]]]):
    """Field for an adjancency list."""

    default = dict

    @classmethod
    @override
    def build_transformer(cls) -> T.Transformer[Any]:
        """Build the transformer for this field."""
        return T.MapT(
            key=T.FuncT(func=int),
            value=T.ListT(value=T.FuncT(func=int)),
            sep=('-1', ' -1\n'),
            terminal='-1',
        )


class EdgeListField(TransformerField[list[Sequence[int]]]):
    """Field for a list of edges."""

    default = list

    @classmethod
    @override
    def build_transformer(cls) -> T.Transformer[Any]:
        """Build the transformer for this field."""
        edge = T.ListT(value=T.FuncT(func=int), size=2)
        return T.ListT(value=edge, terminal='-1', sep='\n')


class MatrixField(TransformerField[list[Sequence[float]]]):
    """Field for a matrix of numbers."""

    default = list

    @classmethod
    @override
    def build_transformer(cls) -> T.Transformer[Any]:
        """Build the transformer for this field."""
        row = T.ListT(value=T.NumberT())
        return T.ListT(value=row, sep='\n')

    @override
    def parse(self, text: str) -> list[Sequence[float]]:
        """Parse the rows, dropping the SOP dimension row."""
        rows = super().parse(text)
        # SOP files repeat the dimension as a leading one-value row inside
        # EDGE_WEIGHT_SECTION (e.g. ESC07 starts with a lone "9"); drop it so
        # ``edge_weights`` is the plain ``dimension x dimension`` matrix.
        # Only a lone n followed by an n x n block counts: a triangular matrix
        # can also start with a one-value row.
        if len(rows) > 1 and len(rows[0]) == 1:
            size, matrix = rows[0][0], rows[1:]
            if size == len(matrix) and all(len(row) == size for row in matrix):
                return matrix
        return rows


class EdgeDataField(
    TransformerField[list[Sequence[int]] | dict[int, Sequence[int]]]
):
    """Field for edge data."""

    default = dict

    @classmethod
    @override
    def build_transformer(cls) -> T.Transformer[Any]:
        """Build the transformer for this field."""
        # The adjacency-list transformer loosely accepts edge-list text (one
        # key, one long value list), so try the stricter edge list first.
        # ADJ_LIST rows ("u v w ... -1") fail its two-integer size and fall
        # back.
        edge_list = EdgeListField.build_transformer()
        adj_list = AdjacencyListField.build_transformer()
        return T.UnionT(edge_list, adj_list)


class DepotsField(TransformerField[list[int]]):
    """Field for depots."""

    default = list

    @classmethod
    @override
    def build_transformer(cls) -> T.Transformer[Any]:
        """Build the transformer for this field."""
        depot = T.FuncT(func=int)
        return T.ListT(value=depot, terminal='-1')


class DemandsField(TransformerField[dict[int, int]]):
    """Field for demands."""

    default = dict

    @classmethod
    @override
    def build_transformer(cls) -> T.Transformer[Any]:
        """Build the transformer for this field."""
        node = T.FuncT(func=int)
        demand = T.FuncT(func=int)
        return T.MapT(key=node, value=demand, sep='\n')


class ToursField(Field[list[list[int]]]):
    """Field for one or more tours."""

    default = list

    def __init__(self, *args: Any, require_terminal: bool = True) -> None:
        """Set up the terminal patterns."""
        super().__init__(*args)
        self.terminal = '-1'
        self.require_terminal = require_terminal
        self._end_terminals = re.compile(rf'(?:(?:\s+|\b|^){self.terminal})+$')
        self._any_terminal = re.compile(
            rf'(?:\s+|\b){self.terminal}(?:\b|\s+)'
        )

    @override
    def parse(self, text: str) -> list[list[int]]:
        """Parse the text into a list of tours.

        :param str text: text to parse
        :return: tours
        :rtype: list
        """
        text = text.strip()
        if not text:
            return []

        match = self._end_terminals.search(text)
        # terminal must terminate, if required
        if not match and self.require_terminal:
            terminal = text.split()[-1]
            error = f'must terminate in "{self.terminal}", not {terminal!r}'
            raise exceptions.ParsingError(error)

        # trim the terminal if present
        if match:
            text = text[: match.start()]

        # split the texts and filter out the empties
        texts = self._any_terminal.split(text)
        texts = list(filter(None, texts))
        if not texts:
            return []

        # convert the tours from texts to integer lists
        tours: list[list[int]] = []
        for chunk in texts:
            try:
                tour = [int(n) for n in chunk.strip().split()]
            except ValueError as e:  # noqa: PERF203 reports the bad tour
                error = f'could not convert text to node index: {e!r}'
                raise exceptions.ParsingError(error) from e
            else:
                tours.append(tour)

        return tours

    @override
    def render(self, value: list[list[int]]) -> str:
        """Render the tours as text.

        :param list value: tours to render
        :return: rendered text
        :rtype: str
        """
        if not value:
            return ''

        tour_strings: list[str] = []
        for tour in value:
            if tour:
                tour_string = ' '.join(str(i) for i in tour)
                tour_strings.append(f'{tour_string} -1')

        if tour_strings:
            tour_strings += ['-1']

        return '\n'.join(tour_strings)
