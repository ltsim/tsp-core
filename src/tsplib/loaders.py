"""Functions for loading TSPLIB problems from files, file objects and text."""

from __future__ import annotations

from typing import IO, TYPE_CHECKING, Any, TypeVar, overload

from deprecated.sphinx import deprecated

from . import models

if TYPE_CHECKING:
    import os
    from collections.abc import Callable

_P = TypeVar('_P', bound=models.Problem)


@overload
def load(
    filepath: str | os.PathLike[str] | int,
    problem_class: None = None,
    special: Callable[[Any, Any], float] | None = None,
) -> models.StandardProblem: ...


@overload
def load(
    filepath: str | os.PathLike[str] | int,
    problem_class: type[_P],
    special: Callable[[Any, Any], float] | None = None,
) -> _P: ...


def load(
    filepath: str | os.PathLike[str] | int,
    problem_class: type[models.Problem] | None = None,
    special: Callable[[Any, Any], float] | None = None,
) -> models.Problem:
    """Load a problem at the given filepath.

    :param str filepath: path to a TSPLIB problem file
    :param type problem_class: special/custom problem class
    :param callable special: special/custom distance function
    :return: problem instance
    :rtype: :class:`~Problem`
    """
    with open(filepath) as f:  # noqa: PTH123 - open() also accepts file descriptors
        return read(f, special=special, problem_class=problem_class)


@overload
def read(
    f: IO[str],
    problem_class: None = None,
    special: Callable[[Any, Any], float] | None = None,
) -> models.StandardProblem: ...


@overload
def read(
    f: IO[str],
    problem_class: type[_P],
    special: Callable[[Any, Any], float] | None = None,
) -> _P: ...


def read(
    f: IO[str],
    problem_class: type[models.Problem] | None = None,
    special: Callable[[Any, Any], float] | None = None,
) -> models.Problem:
    """Read a problem from a file-like object.

    :param file f: file-like object
    :param type problem_class: special/custom problem class
    :param callable special: special/custom distance function
    :return: problem instance
    :rtype: :class:`~Problem`
    """
    return parse(f.read(), special=special, problem_class=problem_class)


@overload
def parse(
    text: str,
    problem_class: None = None,
    special: Callable[[Any, Any], float] | None = None,
) -> models.StandardProblem: ...


@overload
def parse(
    text: str,
    problem_class: type[_P],
    special: Callable[[Any, Any], float] | None = None,
) -> _P: ...


def parse(
    text: str,
    problem_class: type[models.Problem] | None = None,
    special: Callable[[Any, Any], float] | None = None,
) -> models.Problem:
    """Load a problem from raw text.

    :param str text: text of a TSPLIB problem
    :param type problem_class: special/custom problem class
    :param callable special: special/custom distance function
    :return: problem instance
    :rtype: :class:`~Problem`
    """
    problem_cls = problem_class or models.StandardProblem
    return problem_cls.parse(text, special=special)


###############################################################################
#                                                                             #
#                        DEPRECATED LOADERS BELOW                             #
#                                                                             #
###############################################################################


@deprecated(
    version='7.0.0',
    reason='Will be removed in newer versions. Use `tsplib.load` instead.',
)
def load_problem(
    filepath: str | os.PathLike[str] | int,
    special: Callable[[Any, Any], float] | None = None,
) -> models.StandardProblem:
    """Load a problem at the given filepath.

    :param str filepath: path to a TSPLIB problem file
    :param callable special: special/custom distance function
    :return: problem instance
    :rtype: :class:`~Problem`
    """
    return load(filepath, special=special)


@deprecated(
    version='7.0.0',
    reason='Will be removed in newer versions. Use `tsplib.load` instead.',
)
def load_solution(
    filepath: str | os.PathLike[str] | int,
) -> models.StandardProblem:
    """Load a solution at the given filepath.

    :param str filepath: path to a TSPLIB solution file
    :return: solution instance
    :rtype: :class:`~tsplib.models.StandardProblem`
    """
    return load(filepath)


@deprecated(
    version='7.0.0',
    reason='Will be removed in newer versions. Use `tsplib.load` instead.',
)
def load_unknown(
    filepath: str | os.PathLike[str] | int,
) -> models.StandardProblem:
    """Load any TSPLIB file.

    This is particularly useful when you do not know in advance
    whether the file contains a problem or a solution.

    :param str filepath: path to a TSPLIB problem file
    :return: either a problem or solution instance
    """
    return load(filepath)


@deprecated(
    version='7.0.0',
    reason='Will be removed in newer versions. Use `tsplib.parse` instead.',
)
def load_problem_fromstring(
    text: str, special: Callable[[Any, Any], float] | None = None
) -> models.StandardProblem:
    """Load a problem from raw text.

    :param str text: text of a TSPLIB problem
    :param callable special: special/custom distance function
    :return: problem instance
    :rtype: :class:`~Problem`
    """
    return parse(text, special=special)


@deprecated(
    version='7.0.0',
    reason='Will be removed in newer versions. Use `tsplib.parse` instead.',
)
def load_solution_fromstring(text: str) -> models.StandardProblem:
    """Load a solution from raw text.

    :param str text: text of a TSPLIB solution
    :return: solution instance
    :rtype: :class:`~tsplib.models.StandardProblem`
    """
    return parse(text)


@deprecated(
    version='7.0.0',
    reason='Will be removed in newer versions. Use `tsplib.parse` instead.',
)
def load_unknown_fromstring(text: str) -> models.StandardProblem:
    """Load any problem/solution from raw text.

    This is particularly useful when you do not know in advance
    whether the file contains a problem or a solution.

    :param str text: text of a TSPLIB problem/solution
    :return: either a problem or solution instance
    """
    return parse(text)
