"""Exceptions raised by tsplib."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from typing_extensions import Self

__all__ = [
    'ParsingError',
    'RenderingError',
    'TsplibError',
    'ValidationError',
]


class TsplibError(Exception):
    """Base exception for all tsplib errors."""

    @classmethod
    def wrap(cls, exc: BaseException, message: str) -> Self:
        """Return a new ``cls`` instance built from ``exc`` and ``message``."""
        if exc.args and exc.args[0]:
            message = f'{message}: {exc.args[0]}'
        return cls(message, *exc.args[1:])

    def amend(self, message: str) -> Self:
        """Return a copy of this error with ``message`` prefixed."""
        return self.__class__.wrap(self, message)


class ValidationError(TsplibError):
    """Exception raised when a problem fails validation."""


class ParsingError(TsplibError, ValueError):
    """Exception raised when a value cannot be parsed from the text."""


class RenderingError(TsplibError, ValueError):
    """Exception raised when a value cannot be rendered into text."""
