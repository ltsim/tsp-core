"""Split and join text with separate input and output separators."""

from __future__ import annotations


class BiSep:
    """Splits and joins text using separate input and output separators."""

    def __init__(
        self, *, in_: str | None = None, out: str | None = ' '
    ) -> None:
        """Create a splitter with input and output separators."""
        self.i = in_
        self.o = out

    def split(self, text: str, maxsplit: int | None = None) -> list[str]:
        """Split ``text`` on the input separator, up to ``maxsplit`` times."""
        maxsplit = -1 if maxsplit is None else maxsplit
        return text.split(self.i, maxsplit=maxsplit)

    def join(self, items: list[str]) -> str:
        """Join ``items`` with the output separator, defaulting to a space."""
        o = ' ' if self.o is None else self.o
        return o.join(items)


def from_value(value: str | tuple[str | None, str | None] | None) -> BiSep:
    """Build a BiSep from None, a separator string, or an (in, out) pair.

    Raises ValueError if ``value`` is not one of those forms.
    """
    if value is None or isinstance(value, str):
        i, o = value, value
    else:
        try:
            i, o = value
        except Exception:  # noqa: BLE001 keeps ValueError contract
            msg = f'must be a string or an in/out tuple, not {value}'
            raise ValueError(msg) from None
    return BiSep(in_=i, out=o)
