"""Problem models built from declared fields."""

from __future__ import annotations

import contextlib
import io
import itertools
import re
from typing import TYPE_CHECKING, Any, ClassVar, cast

import networkx as nx

from . import distances, matrix, utils
from . import fields as F

if TYPE_CHECKING:
    import os
    from collections.abc import Callable, Iterable, Iterator, Sequence
    from typing import IO

    from typing_extensions import Self


class FileMeta(type):
    """Collect the fields declared on a class into lookup tables."""

    def __new__(  # noqa: C901 the MRO merge reads best in one place
        mcs,
        class_name: str,
        bases: tuple[type, ...],
        attrs: dict[str, Any],
    ) -> FileMeta:
        """Create the class, moving its fields into the lookup tables."""
        # we need to map the fields by keyword and by field name
        # data is a dictionary of class attributes, some of which are fields
        # we need to pop the fields out and use them to create two maps
        # one by keyword and one by field name

        # first, we transform all Field attrs into these mappings
        current: dict[str, dict[str, Any]] = {
            'fields_by_name': {},
            'fields_by_keyword': {},
            'names_by_keyword': {},
            'keywords_by_name': {},
        }
        for name, value in list(attrs.items()):
            if isinstance(value, F.Field):
                current['fields_by_name'][name] = value
                current['fields_by_keyword'][value.keyword] = value
                current['names_by_keyword'][value.keyword] = name
                current['keywords_by_name'][name] = value.keyword
                attrs.pop(name)
        attrs.update(current)

        # use the data to build a new class
        new_class = super().__new__(mcs, class_name, bases, attrs)

        for key in current:
            # merge together the data from all classes in the class
            # hierarchy by traversing them in reverse MRO order.
            data: dict[str, Any] = {}
            for base in reversed(new_class.__mro__):
                if hasattr(base, key):
                    data.update(getattr(base, key))

                # Be sure to take care of attribute hiding. This
                # feature allows subclasses to "remove" (hide) fields
                # already defined by one of the parent classes.
                for name, base_value in list(base.__dict__.items()):
                    if base_value is None and name in data:
                        value = data.pop(name)
                        if isinstance(value, F.Field):
                            work = {
                                name: ['fields_by_name', 'keywords_by_name'],
                                value.keyword: [
                                    'fields_by_keyword',
                                    'names_by_keyword',
                                ],
                            }
                            for k2, keys in work.items():
                                for k1 in keys:
                                    # TODO: logging
                                    with contextlib.suppress(KeyError):
                                        del data[k1][k2]

            # set the final value on the new class
            setattr(new_class, key, data)

        return new_class


class Problem(metaclass=FileMeta):
    """Base class for all problems.

    :param data: name-value data
    """

    # filled in by FileMeta; annotations only, so no attribute is created here
    fields_by_name: ClassVar[dict[str, F.Field[Any]]]
    fields_by_keyword: ClassVar[dict[str, F.Field[Any]]]
    names_by_keyword: ClassVar[dict[str, str]]
    keywords_by_name: ClassVar[dict[str, str]]

    _defaults: dict[str, Any]

    def __init__(self, **data: Any) -> None:
        """Set every keyword argument as an attribute."""
        super().__init__()
        # every keyword argument becomes an attribute
        for name, value in data.items():
            setattr(self, name, value)
        self._defaults = {}

    @classmethod
    def parse(cls, text: str, **options: Any) -> Self:
        """Parse text into a problem instance.

        Any keyword options are passed to the class constructor. If a keyword
        argument has the same name as a field then they will collide and cause
        an error.

        :param str text: problem text
        :param options: any keyword arguments to pass to the constructor
        :return: problem instance
        :rtype: :class:`Problem`
        """
        # prepare the regex for all known keys
        keywords = '|'.join(cls.fields_by_keyword)
        sep = r"""\s*:\s*|\s*\n"""
        # EOF may also be the very end of the text, as ``render`` writes it
        pattern = rf'({keywords}|EOF)(?:{sep}|(?<=EOF)\s*\Z)'

        # split the whole text by known keys
        regex = re.compile(pattern, re.MULTILINE)
        __, *results = regex.split(text)

        # pair keys and values
        field_keywords = results[::2]
        field_values = results[1::2]

        # parse into a dictionary
        data: dict[str, Any] = {}
        pairs = zip(field_keywords, field_values, strict=False)
        for keyword, value in pairs:
            if keyword != 'EOF':
                field = cls.fields_by_keyword[keyword]
                name = cls.names_by_keyword[keyword]
                data[name] = field.parse(value.strip())

        # return as a model, letting options and field data potentially collide
        return cls(**data, **options)

    @classmethod
    def load(
        cls, filepath: str | os.PathLike[str] | int, **options: Any
    ) -> Self:
        """Load a problem instance from a text file.

        Any keyword options are passed to the class constructor. If a keyword
        argument has the same name as a field then they will collide and cause
        an error.

        :param str filepath: path to a problem file
        :param options: any keyword arguments to pass to the constructor
        :return: problem instance
        :rtype: :class:`Problem`
        """
        with open(filepath) as f:  # noqa: PTH123 also takes descriptors
            return cls.read(f, **options)

    @classmethod
    def read(cls, fp: IO[str], **options: Any) -> Self:
        """Read a problem instance from a file-like object.

        Any keyword options are passed to the class constructor. If a keyword
        argument has the same name as a field then they will collide and cause
        an error.

        :param str fp: a file-like object
        :param options: any keyword arguments to pass to the constructor
        :return: problem instance
        :rtype: :class:`Problem`
        """
        return cls.parse(fp.read(), **options)

    def __str__(self) -> str:
        """Return the problem in TSPLIB format."""
        return self.render()

    # Hidden from type checkers: with it visible, every unknown attribute
    # would type-check as Any.
    if not TYPE_CHECKING:

        def __getattribute__(self, name: str) -> Any:
            """Fall back to the field default for unset fields."""
            # check for a value like normal
            try:
                attrs = object.__getattribute__(self, '__dict__')
                return attrs[name]
            except KeyError:
                pass

            # value missing, so try to return the default
            # for the correpsonding field
            try:
                cls = object.__getattribute__(self, '__class__')
                field = cls.fields_by_name[name]
            except KeyError:
                pass
            else:
                # return a single default object
                default = field.get_default_value()
                if name in self._defaults and self._defaults[name] != default:
                    # if the default has been altered, set it as the value
                    setattr(self, name, self._defaults[name])
                else:
                    # we don't have a default yet, save this one
                    self._defaults[name] = default
                return self._defaults[name]

            # not a field, so punt to the super implementation
            return super().__getattribute__(name)

    def as_dict(
        self,
        by_keyword: bool = False,  # noqa: FBT001, FBT002 public signature
    ) -> dict[str, Any]:
        """Return the problem data as a dictionary.

        :param bool by_keyword: use keywords (True) or names (False) or keys
        :return: problem data
        :rtype: dict
        """
        data: dict[str, Any] = {}
        for name, field in self.__class__.fields_by_name.items():
            value = getattr(self, name)
            if name in self.__dict__ or value != field.get_default_value():
                key = field.keyword if by_keyword else name
                data[key] = value
        return data

    def as_name_dict(self) -> dict[str, Any]:
        """Return the problem data as a dictionary by field name.

        :return: problem data
        :rtype: dict
        """
        return self.as_dict(by_keyword=False)

    def as_keyword_dict(self) -> dict[str, Any]:
        """Return the problem data as a dictionary by field keyword.

        :return: problem data
        :rtype: dict
        """
        return self.as_dict(by_keyword=True)

    def render(self) -> str:
        """Return the problem in TSPLIB format."""
        # render each value by keyword
        rendered = self.as_name_dict()
        for name in list(rendered):
            value = rendered.pop(name)
            field = self.__class__.fields_by_name[name]
            if name in self.__dict__ or value != field.get_default_value():
                rendered[field.keyword] = field.render(value)

        # build keyword-value pairs with the separator
        kvpairs: list[str] = []
        for keyword, value in rendered.items():
            sep = ':\n' if '\n' in value else ': '
            kvpairs.append(f'{keyword}{sep}{value}')
        kvpairs.append('EOF')

        # join and return the result
        return '\n'.join(kvpairs)

    def save(self, filename: str | os.PathLike[str] | int) -> None:
        """Write the problem to a file."""
        # render first: opening the file truncates it
        buffer = io.StringIO()
        self.write(buffer)
        with open(filename, 'w') as f:  # noqa: PTH123 also takes descriptors
            f.write(buffer.getvalue())

    def write(self, fp: IO[str]) -> None:
        """Write the problem to a file-like object."""
        fp.write(self.render())

    def validate(self) -> None:
        """Validate the problem; the base implementation accepts anything."""


class StandardProblem(Problem):
    """Standard problem as outlined in the original TSLIB95 documentation.

    The available fields and their keywords are:

     * ``name`` - NAME
     * ``comment`` - COMMENT
     * ``type`` - TYPE
     * ``dimension`` - DIMENSION
     * ``capacity`` - CAPACITY
     * ``edge_weight_type`` - EDGE_WEIGHT_TYPE
     * ``edge_weight_format`` - EDGE_WEIGHT_FORMAT
     * ``edge_data_format`` - EDGE_DATA_FORMAT
     * ``node_coord_type`` - NODE_COORD_TYPE
     * ``display_data_type`` - DISPLAY_DATA_TYPE
     * ``depots`` - DEPOT_SECTION
     * ``demands`` - DEMAND_SECTION
     * ``node_coords`` - NODE_COORD_SECTION
     * ``edge_weights`` - EDGE_WEIGHT_SECTION
     * ``display_data`` - DISPLAY_DATA_SECTION
     * ``edge_data`` - EDGE_DATA_SECTION
     * ``fixed_edges`` - FIXED_EDGES_SECTION
     * ``tours`` - TOUR_SECTION

    For SPECIAL problems, the special function receives the coordinates of the
    start and end nodes and returns the weight of the edge that joins them. It
    must be provided at construction time; assigning the ``special`` attribute
    later replaces it.

    :param callable special: special function for distance
    :param data: name-value data
    """

    name = F.StringField('NAME')
    comment = F.StringField('COMMENT')
    type = F.StringField('TYPE')
    dimension = F.IntegerField('DIMENSION')

    capacity = F.IntegerField('CAPACITY')
    node_coord_type = F.StringField('NODE_COORD_TYPE')
    edge_weight_type = F.StringField('EDGE_WEIGHT_TYPE')
    display_data_type = F.StringField('DISPLAY_DATA_TYPE')
    edge_weight_format = F.StringField('EDGE_WEIGHT_FORMAT')
    edge_data_format = F.StringField('EDGE_DATA_FORMAT')

    node_coords = F.IndexedCoordinatesField(
        'NODE_COORD_SECTION', dimensions=(2, 3)
    )
    edge_data = F.EdgeDataField('EDGE_DATA_SECTION')
    edge_weights = F.MatrixField('EDGE_WEIGHT_SECTION')
    display_data = F.IndexedCoordinatesField(
        'DISPLAY_DATA_SECTION', dimensions=2
    )
    fixed_edges = F.EdgeListField('FIXED_EDGES_SECTION')
    depots = F.DepotsField('DEPOT_SECTION')
    demands = F.DemandsField('DEMAND_SECTION')

    tours = F.ToursField('TOUR_SECTION')

    _special: Callable[[Any, Any], float] | None
    _wfunc: Callable[[int, int], float]

    def __init__(
        self,
        special: Callable[[Any, Any], float] | None = None,
        **data: Any,
    ) -> None:
        """Set the data, then build the weight function."""
        super().__init__(**data)
        # replaced by the special setter on the next line
        self._wfunc = None  # type: ignore[assignment]
        self.special = special

    @property
    def special(self) -> Callable[[Any, Any], float] | None:
        """Special distance function.

        Special/custom distance functions must accept two coordinates of
        appropriate dimension and return the distance between them.
        """
        return self._special

    @special.setter
    def special(self, func: Callable[[Any, Any], float] | None) -> None:
        self._special = func
        self._wfunc = self._create_wfunc(special=func)

    def get_weight(self, start: int, end: int) -> float:
        """Return the weight of the edge between start and end.

        This method provides a single way to obtain edge weights regardless of
        whether the problem uses an explicit matrix or a distance function.

        :param int start: starting node index
        :param int end: ending node index
        :return: weight of the edge between start and end
        :rtype: float
        """
        return self._wfunc(start, end)

    def is_explicit(self) -> bool:
        """Check whether the problem specifies edge weights explicitly.

        :return: True if the problem specifies edge weights explicitly
        :rtype: bool
        """
        return self.edge_weight_type == 'EXPLICIT'

    def is_full_matrix(self) -> bool:
        """Check whether the problem is specified as a full matrix.

        :return: True if the problem is specified as a full matrix
        :rtype: bool
        """
        return self.edge_weight_format == 'FULL_MATRIX'

    def is_weighted(self) -> bool:
        """Check whether the problem has weighted edges.

        A problem is considered unweighted if neither the EDGE_WEIGHT_FORMAT
        nor the EDGE_WEIGHT_TYPE are defined.

        :return: True if the problem is weighted
        :rtype: bool
        """
        return bool(self.edge_weight_format) or bool(self.edge_weight_type)

    def is_special(self) -> bool:
        """Check whether the problem is special.

        SPECIAL problems require a special distance function.

        :return: True if the problem requires a special distance function
        :rtype: bool
        """
        return self.edge_weight_type == 'SPECIAL'

    def is_complete(self) -> bool:
        """Check whether the problem specifies a complete graph.

        :return: True if the problem specifies a complete graph
        :rtype: bool
        """
        return not bool(self.edge_data_format)

    def is_symmetric(self) -> bool:
        """Check whether the problem is symmetrical.

        .. warning::

            Although a result of ``True`` guarantees symmetry, a value of
            ``False`` merely indicates the *possibility* for asymmetry. Avoid
            using ``not problem.is_symmetric()`` when possible.

        :return: True if the problem is symmetrical
        :rtype: bool
        """
        return not self.is_full_matrix() and not self.is_special()

    def is_depictable(self) -> bool:
        """Check whether the problem can be depicted.

        A problem is depictable if it has display data or has node coordinates
        and does not specify NO_DISPLAY.

        :return: True if the problem can be depicted
        :rtype: bool
        """
        if bool(self.display_data):
            return True

        if self.display_data_type == 'NO_DISPLAY':
            return False

        return bool(self.node_coords)

    def trace_tours(self, tours: Iterable[Iterable[int]]) -> list[float]:
        """Return the weights of the given tours.

        Each tour is a list of node indices. The weights returned are the sum
        of the individual weights of the edges in each tour including the final
        edge back to the starting node.

        The list of weights returned parallels the list of tours given so that
        ``weights[i]`` corresponds to ``tours[i]``::

            weights = p.trace_tours(tours)

        :param list tours: one or more lists of node indices
        :return: one weight for each given tour
        :rtype: list
        """
        solutions: list[float] = []
        for tour in tours:
            edges = utils.pairwise(tour)
            weight = sum(self.get_weight(i, j) for i, j in edges)
            solutions.append(weight)
        return solutions

    def trace_canonical_tour(self) -> float:
        """Return the weight of the canonical tour.

        The "canonical tour" uses the nodes in order. This method is present
        primarily for testing and purposes.

        :return: weight of the canonical tour
        :rtype: float
        """
        nodes = list(self.get_nodes())
        return self.trace_tours([nodes])[0]

    def get_nodes(self) -> Iterator[int]:
        """Return an iterator over the nodes.

        This method provides a single way to obtain the nodes of a problem
        regardless of how it is specified. However, if the nodes are not
        specified, the EDGE_DATA_FORMAT is not set, and DIMENSION has no value,
        then nodes are undefined.

        :return: nodes
        :rtype: iter
        :raises ValueError: if the nodes are undefined
        """
        if self.node_coords:
            return iter(sorted(self.node_coords))

        if self.display_data:
            return iter(sorted(self.display_data))

        nodes: set[int] = set()
        if self.edge_data_format == 'EDGE_LIST':
            for a, b in cast('list[Sequence[int]]', self.edge_data):
                nodes.update({a, b})
            return iter(sorted(nodes))

        if self.edge_data_format == 'ADJ_LIST':
            adjacency = cast('dict[int, Sequence[int]]', self.edge_data)
            for a, ends in adjacency.items():
                nodes.update({a, *ends})
            return iter(sorted(nodes))

        if self.demands:
            return iter(sorted(self.demands))

        try:
            return iter(range(self.dimension))
        except Exception as e:
            msg = 'undefined nodes'
            raise ValueError(msg) from e

    def get_edges(self) -> Iterator[Sequence[int]]:
        """Return an iterator over the edges.

        This method provides a single way to obtain the edges of a problem
        regardless of how it is specified. If the EDGE_DATA_FORMAT is not set
        and the nodes are undefined, then the edges are also undefined.

        :return: edges
        :rtype: iter
        :raises ValueError: if the nodes and therefore the edges are undefined
        """
        if self.edge_data_format == 'EDGE_LIST':
            yield from cast('list[Sequence[int]]', self.edge_data)
        elif self.edge_data_format == 'ADJ_LIST':
            adjacency = cast('dict[int, Sequence[int]]', self.edge_data)
            for i, adj in adjacency.items():
                yield from ((i, j) for j in adj)
        else:
            yield from itertools.product(self.get_nodes(), self.get_nodes())

    def get_display(self, i: int) -> Sequence[float] | None:
        """Return the display data for node at index *i*.

        If the problem is not depictable, None is returned instead.

        :param int i: node index
        :return: display data for node i
        """
        if self.is_depictable():
            try:
                return self.display_data[i]
            except (KeyError, TypeError):
                return self.node_coords[i]
        else:
            # TODO: raise an exception instead
            return None

    def get_graph(
        self,
        normalize: bool = False,  # noqa: FBT001, FBT002 public signature
    ) -> nx.Graph[int]:
        """Return a networkx graph instance representing the problem.

        The metadata of the problem is associated with the graph itself.
        Additional problem information is associated with the nodes and edges.
        For example:

        .. code-block:: python

            >>> G = problem.get_graph()
            >>> G.graph
            {'name': 'burma14',
             'comment': '14-Staedte in Burma (Zaw Win)',
             'type': 'TSP',
             'dimension': 14,
             'capacity': 0}
            >>> G.nodes[1]
            {'coord': [16.47, 96.1],
             'display': None,
             'demand': None,
             'is_depot': False}
            >>> G.edges[1, 2]
            {'weight': 2, 'is_fixed': False}

        A :class:`networkx.DiGraph` is returned for FULL_MATRIX and SPECIAL
        problems, whose weights may be asymmetric. Optionally, the nodes can
        be renamed to be sequential and zero-indexed.

        :param bool normalize: rename nodes to be zero-indexed
        :return: graph
        :rtype: :class:`networkx.Graph`
        """
        # directed graphs are fundamentally different
        graph: nx.Graph[int] = (
            nx.Graph() if self.is_symmetric() else nx.DiGraph()
        )

        # add basic graph metadata
        graph.graph['name'] = self.name
        graph.graph['comment'] = self.comment
        graph.graph['type'] = self.type
        graph.graph['dimension'] = self.dimension
        graph.graph['capacity'] = self.capacity

        # set up a map from original node name to new node name
        nodes = list(self.get_nodes())
        if normalize:
            names = {n: i for i, n in enumerate(nodes)}
        else:
            names = {n: n for n in nodes}

        # add every node with some associated metadata
        for n in nodes:
            is_depot = n in self.depots
            graph.add_node(
                names[n],
                coord=self.node_coords.get(n),
                display=self.display_data.get(n),
                demand=self.demands.get(n),
                is_depot=is_depot,
            )

        # add every edge with some associated metadata
        fixed = {tuple(edge) for edge in self.fixed_edges}
        if not graph.is_directed():
            fixed |= {(b, a) for a, b in fixed}
        for a, b in self.get_edges():
            weight = self.get_weight(a, b)
            is_fixed = (a, b) in fixed
            graph.add_edge(
                names[a], names[b], weight=weight, is_fixed=is_fixed
            )

        # return the graph object
        return graph

    def _create_wfunc(
        self, special: Callable[[Any, Any], float] | None = None
    ) -> Callable[[int, int], float]:
        # explicit problems ignore the special function
        if self.is_explicit():
            weights = self._create_explicit_matrix()
            return lambda i, j: weights[i, j]

        wfunc: Callable[[Any, Any], float]
        if self.is_special():
            # use the special weight function
            if special is None:
                msg = 'missing needed special weight function'
                raise Exception(msg)  # noqa: TRY002 callers may catch it
            wfunc = special
        elif self.is_weighted():
            # use a predefined weight function
            wfunc = distances.TYPES[cast('str', self.edge_weight_type)]
        else:
            # unweighted problems
            return lambda i, j: 1  # noqa: ARG005 same signature

        # Wrap whatever distance function we have so that it takes node
        # indexes instead of directly taking coordinates.
        def adapter(i: int, j: int) -> float:
            return wfunc(self.node_coords[i], self.node_coords[j])

        return adapter

    def _create_explicit_matrix(self) -> matrix.Matrix:
        # instantiate the right matrix class for the problem
        m = min(self.get_nodes())
        matrix_class = matrix.TYPES[cast('str', self.edge_weight_format)]
        weights = list(itertools.chain(*self.edge_weights))
        return matrix_class(weights, self.dimension, min_index=m)
