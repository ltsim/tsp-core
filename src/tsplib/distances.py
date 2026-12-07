"""Distance functions for the TSPLIB problem types."""

from __future__ import annotations

import functools
import math
from typing import TYPE_CHECKING

from . import utils

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

__all__ = [
    'TYPES',
    'euclidean',
    'geographical',
    'manhattan',
    'maximum',
    'pseudo_euclidean',
    'xray',
]


def euclidean(
    start: Sequence[float],
    end: Sequence[float],
    round: Callable[[float], float] = utils.nint,  # noqa: A002  # public keyword
) -> float:
    """Return the Euclidean distance between start and end.

    This is capable of performing distance calculations for EUC_2D and
    EUC_3D problems. If ``round=math.ceil`` is passed, this is suitable for
    CEIL_2D problems as well.

    :param tuple start: *n*-dimensional coordinate
    :param tuple end: *n*-dimensional coordinate
    :param callable round: function to use to round the result
    :return: rounded distance
    """
    if len(start) != len(end):
        msg = 'dimension mismatch between start and end'
        raise ValueError(msg)

    square_distance = sum(d * d for d in utils.deltas(start, end))
    distance = math.sqrt(square_distance)

    return round(distance)


def manhattan(
    start: Sequence[float],
    end: Sequence[float],
    round: Callable[[float], float] = utils.nint,  # noqa: A002  # public keyword
) -> float:
    """Return the Manhattan distance between start and end.

    This is capable of performing distance calculations for MAN_2D and
    MAN_3D problems.

    :param tuple start: *n*-dimensional coordinate
    :param tuple end: *n*-dimensional coordinate
    :param callable round: function to use to round the result
    :return: rounded distance
    """
    if len(start) != len(end):
        msg = 'dimension mismatch between start and end'
        raise ValueError(msg)

    distance = sum(abs(d) for d in utils.deltas(start, end))

    return round(distance)


def maximum(
    start: Sequence[float],
    end: Sequence[float],
    round: Callable[[float], float] = utils.nint,  # noqa: A002  # public keyword
) -> float:
    """Return the Maximum distance between start and end.

    This is capable of performing distance calculations for MAX_2D and
    MAX_3D problems.

    :param tuple start: *n*-dimensional coordinate
    :param tuple end: *n*-dimensional coordinate
    :param callable round: function to use to round the result
    :return: rounded distance
    """
    if len(start) != len(end):
        msg = 'dimension mismatch between start and end'
        raise ValueError(msg)

    distance = max(abs(d) for d in utils.deltas(start, end))

    return round(distance)


def geographical(
    start: Sequence[float],
    end: Sequence[float],
    round: Callable[[float], float] = utils.nint,  # noqa: A002, ARG001  # public keyword
    radius: float = 6378.388,
) -> float:
    """Return the geographical distance between start and end.

    This is capable of performing distance calculations for GEO problems.

    :param tuple start: *n*-dimensional coordinate
    :param tuple end: *n*-dimensional coordinate
    :param callable round: function to use to round the result
    :param float radius: the radius of the Earth
    :return: rounded distance
    """
    if len(start) != len(end):
        msg = 'dimension mismatch between start and end'
        raise ValueError(msg)

    start_geo = utils.RadianGeo(start)
    end_geo = utils.RadianGeo(end)

    q1 = math.cos(start_geo.lng - end_geo.lng)
    q2 = math.cos(start_geo.lat - end_geo.lat)
    q3 = math.cos(start_geo.lat + end_geo.lat)
    distance = radius * math.acos(0.5 * ((1 + q1) * q2 - (1 - q1) * q3)) + 1

    return int(distance)


def pseudo_euclidean(
    start: Sequence[float],
    end: Sequence[float],
    round: Callable[[float], float] = utils.nint,  # noqa: A002  # public keyword
) -> float:
    """Return the pseudo-Euclidean distance between start and end.

    This is capable of performing distance calculations for ATT problems.

    :param tuple start: *n*-dimensional coordinate
    :param tuple end: *n*-dimensional coordinate
    :param callable round: function to use to round the result
    :return: rounded distance
    """
    if len(start) != len(end):
        msg = 'dimension mismatch between start and end'
        raise ValueError(msg)

    square_sum = sum(d * d for d in utils.deltas(start, end))
    value = math.sqrt(square_sum / 10)

    # with nint does this not equate to ceil? and what about other cases?
    distance = round(value)
    if distance < value:
        distance += 1
    return distance


def xray(  # noqa: PLR0913, PLR0917  # signature is part of the public API
    start: Sequence[float],
    end: Sequence[float],
    sx: float = 1.0,
    sy: float = 1.0,
    sz: float = 1.0,
    round: Callable[[float], float] = utils.nint,  # noqa: A002  # public keyword
) -> float:
    """Return x-ray crystallography distance.

    This is capable of performing distance calculations for xray
    crystallography problems. As is, it is suitable for XRAY1 problems.
    However, using ``sx=1.25``, ``sy=1.5``, and ``sz=1.15`` makes it suitable
    for XRAY2 problems.

    :param tuple start: 3-dimensional coordinate
    :param tuple end: 3-dimensional coordinate
    :param float sx: x motor speed
    :param float sy: y motor speed
    :param float sz: z motor speed
    :return: distance
    """
    dimensions = 3
    if len(start) != len(end) or len(start) != dimensions:
        msg = 'start and end must be 3-dimensional'
        raise ValueError(msg)

    dx = abs(start[0] - end[0])
    dx = min(dx, abs(dx - 360))
    dy = abs(start[1] - end[1])
    dz = abs(start[2] - end[2])

    distance = max(dx / sx, dy / sy, dz / sz)
    return round(100.0 * distance)


#: Map of distance function types to distance functions
TYPES: dict[str, Callable[[Sequence[float], Sequence[float]], float]] = {
    'EUC_2D': euclidean,
    'EUC_3D': euclidean,
    'MAX_2D': maximum,
    'MAX_3D': maximum,
    'MAN_2D': manhattan,
    'MAN_3D': manhattan,
    'CEIL_2D': functools.partial(euclidean, round=math.ceil),
    'GEO': geographical,
    'ATT': pseudo_euclidean,
    'XRAY1': xray,
    'XRAY2': functools.partial(xray, sx=1.25, sy=1.5, sz=1.15),
}
