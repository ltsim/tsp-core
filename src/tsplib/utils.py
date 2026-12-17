"""Utility helpers for parsing, arithmetic and formatting."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, TypeVar

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

_T = TypeVar('_T')


def parse_degrees(coord: float) -> float:
    """Parse an encoded geocoordinate value into real degrees.

    :param float coord: encoded geocoordinate value
    :return: real degrees
    :rtype: float
    """
    degrees = int(coord)
    minutes = coord - degrees
    return degrees + minutes * 5 / 3


def nint(x: float) -> int:
    """Round a value to an integer.

    :param float x: original value
    :return: rounded integer
    :rtype: int
    """
    return int(x + 0.5)


def deltas(start: Sequence[float], end: Sequence[float]) -> Iterator[float]:
    """Yield the component-wise differences from ``start`` to ``end``."""
    return (e - s for e, s in zip(end, start, strict=False))


class RadianGeo:
    """A geocoordinate converted to radians."""

    def __init__(self, coord: Sequence[float]) -> None:
        """Parse the latitude and longitude from ``coord``."""
        x, y = coord
        self.lat = self.__class__.parse_component(x)
        self.lng = self.__class__.parse_component(y)

    @staticmethod
    def parse_component(component: float) -> float:
        """Parse an encoded component into radians."""
        return math.radians(parse_degrees(component))


def _int_sum(
    n: int,
    memo: dict[int, int] = {},  # noqa: B006  # memo cache is shared on purpose
) -> int:
    if n not in memo:
        s = n * (n + 1) // 2
        memo[n] = s
    return memo[n]


def integer_sum(n: int, m: int | None = None) -> int:
    """Return the sum of integers from ``m`` (exclusive) up to ``n``.

    With no ``m``, return the sum of integers from 1 to ``n``.
    """
    s = _int_sum(n)
    if m is not None:
        s -= _int_sum(m)
    return s


def pairwise(indexes: Iterable[_T]) -> Iterator[tuple[_T, _T]]:
    """Pair each item with its successor, wrapping around to the first."""
    # double list double in case indexes is an iterator
    starts = list(indexes)
    ends = list(starts)

    # shift the ends by one, and make it circular
    ends += [ends.pop(0)]

    # pair up the neighbors
    return zip(starts, ends, strict=False)


def friendly_join(items: list[str], limit: int | None = None) -> str:
    """Join items into a readable list with an oxford comma.

    If ``limit`` is given, only that many items are kept and the remainder
    is reported as a count.
    """
    if not items:
        return ''

    if limit is not None:
        truncated = len(items) - limit
        items = items[:limit]
        if truncated > 0:
            items.append(f'{truncated} more')

    *items, last_item = items
    if not items:
        return str(last_item)

    # oxford commas are important
    if len(items) == 1:
        return f'{items[0]} and {last_item}'
    return f'{", ".join(items)}, and {last_item}'
