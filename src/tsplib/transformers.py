"""Transformers that convert between text and data."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Generic, TypeVar, cast

from typing_extensions import override

from . import bisep, exceptions, utils

if TYPE_CHECKING:
    from collections.abc import Callable

__all__ = [
    'ContainerT',
    'FuncT',
    'ListT',
    'MapT',
    'NumberT',
    'Transformer',
    'UnionT',
]

_V = TypeVar('_V')


class Transformer(Generic[_V]):
    """Reusable transformer between text and data."""

    def parse(self, text: str) -> _V:
        """Return the value of the text.

        :param str text: the text
        :return: the value
        :raises ~tsplib.exceptions.ParsingError: if the text cannot be parsed
                                                   into a value
        """
        return cast('_V', text)

    def render(self, value: _V) -> str:
        """Return the text for the value.

        :param value: the value
        :return: the text
        """
        if value is None:
            return ''
        return str(value)

    def validate(self, value: _V) -> None:
        """Validate the value.

        :param value: the value
        """


class FuncT(Transformer[_V]):
    """Transformer that simply wraps a parsing function.

    The parsing function must accept a single positional argument for the text
    to parse. It must parse and return the value.

    Values are rendered back into values using the builtin :func:`str`, so it's
    generally best to use this for primitives.

    :param callable func: parsing function
    """

    def __init__(self, *, func: Callable[[str], _V]) -> None:
        """Create the transformer around the parsing function."""
        super().__init__()
        self.func = func

    @override
    def parse(self, text: str) -> _V:
        try:
            return self.func(text)
        except Exception as e:
            raise exceptions.ParsingError.wrap(
                e, 'func transformer error'
            ) from e


class NumberT(Transformer[float]):
    """Transformer for any number, int or float."""

    @override
    def parse(self, text: str) -> float:
        """Parse the text as an int, falling back to a float."""
        try:
            return int(text)
        except ValueError:
            pass
        try:
            return float(text)
        except ValueError:
            pass
        error = f'could not convert text to number: {text}'
        raise exceptions.ParsingError(error)


class ContainerT(Transformer[Any]):
    """Transformer that acts as a generic container.

    :param value: transformer for each item
    :type value: :class:`~tsplib.transformers.Transformer`
    :param str sep: separator between items
    :param str terminal: text that marks the end
    :param bool terminal_required: whether the terminal is required
    :param int size: required number of items
    :param bool filter_empty: filter out empty items (zero-length/blank)
    """

    def __init__(  # noqa: PLR0913 keyword-only options are the public API
        self,
        *,
        value: Transformer[Any] | None = None,
        sep: str | tuple[str | None, str | None] | None = None,
        terminal: str | None = None,
        terminal_required: bool = True,
        size: int | None = None,
        filter_empty: bool = True,
    ) -> None:
        """Create the container transformer."""
        self.child_tf: Transformer[Any] = value or Transformer()
        self.sep = bisep.from_value(sep)
        self.terminal = terminal
        self.terminal_required = terminal_required
        self.size = size
        self.filter_empty = filter_empty

    @override
    def parse(self, text: str) -> Any:  # noqa: C901 keeps error order
        """Parse the text into a container of items.

        :param str text: the text to parse
        :return: container
        """
        # start without unpredictable whitespace
        text = text.strip()

        # if we have a terminal, make sure it's there and remove it
        if bool(self.terminal):
            if not text.endswith(self.terminal) and self.terminal_required:
                msg = (
                    f'must end with {self.terminal}, '
                    f'not "{text[-len(self.terminal) :]}"'
                )
                raise exceptions.ParsingError(msg)
            text = text[: -len(self.terminal)].strip()

        # split the whole text into multiple texts
        try:
            texts = self.split_items(text)
        except Exception as e:
            context = 'could not split the text'
            raise exceptions.ParsingError.wrap(e, context) from e

        # filter out the empties, or don't; it's configurable
        if self.filter_empty:
            texts = list(filter(None, texts))

        # if specified, make sure there's no terminal somwhere in the middle
        if self.terminal is not None:
            try:
                index = texts.index(self.terminal)
            except ValueError:
                pass  # happy path
            else:
                # uh-oh, found one, so raise an exception with the extra items
                extra = texts[index + 1 :]
                error = (
                    f'found {len(extra)} extra items after terminal '
                    f'{self.terminal!r}, first is {extra[0]!r}'
                )
                raise exceptions.ParsingError(error)

        # parse the texts into items, catching all errors by index
        items: list[Any] = []
        errors: list[str] = []
        for i, piece in enumerate(texts):
            try:
                item = self.parse_item(piece)
            except Exception as e:  # noqa: PERF203, BLE001 keeps every item error
                errors.append(f'item.{i}=>{e!r}')
            else:
                items.append(item)

        # join and report any errors
        if errors:
            error = utils.friendly_join(errors, limit=3)
            raise exceptions.ParsingError(error)

        # if the size is specified, make sure its right
        if bool(self.size) and len(items) != self.size:
            error = f'expected {self.size} items, found {len(items)}'
            raise exceptions.ParsingError(error)

        # finally, pack the items into a container and return it
        return self.pack(items)

    @override
    def render(self, value: Any) -> str:
        """Render the container into text.

        :param value: container to render
        :return: text
        """
        # unpack the items from the container and render them
        items = self.unpack(value)
        rendered = [self.render_item(i) for i in items]

        # if there is a terminal, append it
        if bool(self.terminal):
            rendered.append(self.terminal)

        # return the rendered items joined together
        return self.join_items(rendered)

    def parse_item(self, text: str) -> Any:
        """Parse the text into a single item.

        :param str text: the text to parse
        :return: container
        """
        return self.child_tf.parse(text)

    def render_item(self, item: Any) -> str:
        """Render the item into text.

        :param item: item to render
        :return: text
        """
        return self.child_tf.render(item)

    def split_items(self, text: str) -> list[str]:
        """Split the text into multiple items.

        :param str text: text to split
        :return: muliple items
        :rtype: list
        """
        return self.sep.split(text)

    def join_items(self, items: list[str]) -> str:
        """Join zero or more items into a single text.

        :param list items: items to join
        :return: joined text
        :rtype: str
        """
        return self.sep.join(items)

    def pack(self, items: list[Any]) -> Any:
        """Pack the given items into a container.

        :param list items: items to pack
        :return: container with items in it
        """
        raise NotImplementedError

    def unpack(self, container: Any) -> Any:
        """Unpack items from the container.

        :param container: container with items in it
        :return: items from container
        :rtype: list
        """
        raise NotImplementedError


class ListT(ContainerT):
    """Transformer for a list of items."""

    @override
    def pack(self, items: list[Any]) -> list[Any]:
        """Pack the items into a list."""
        return list(items)

    @override
    def unpack(self, container: Any) -> list[Any]:
        """Unpack the items from a list."""
        return list(container)


class MapT(ContainerT):
    """Transformer for a key-value mapping of items.

    :param str kv_sep: separator between keys and values
    :param key: transformer for the keys
    :type key: :class:`~tsplib.transformers.Transformer`
    """

    def __init__(
        self,
        *,
        kv_sep: str | tuple[str | None, str | None] | None = None,
        key: Transformer[Any] | None = None,
        **kwargs: Any,
    ) -> None:
        """Create the mapping transformer."""
        super().__init__(**kwargs)
        self.key_tf: Transformer[Any] = key or Transformer()
        self.kv_sep = bisep.from_value(kv_sep)

    @override
    def parse_item(self, text: str) -> tuple[Any, Any]:
        """Parse the text into a key and value pair."""
        # split the text into a key and value
        try:
            key, value = self.kv_sep.split(text, maxsplit=1)
        except ValueError as e:
            msg = 'expected key-value pair'
            raise exceptions.ParsingError(msg) from e

        # parse each and return a parsed key-value tuple
        return self.parse_key(key), self.parse_value(value)

    @override
    def render_item(self, item: Any) -> str:
        """Render the key-value pair into text."""
        # render the key and value
        k, v = item
        key = self.render_key(k)
        value = self.render_value(v)

        # return them joined
        return self.kv_sep.join([key, value])

    def parse_key(self, text: str) -> Any:
        """Parse the text into a key.

        :param str text: the text to parse
        :return: key
        """
        return self.key_tf.parse(text)

    def render_key(self, key: Any) -> str:
        """Render the key into text.

        :param key: the key to render
        :return: text
        :rtype: str
        """
        return self.key_tf.render(key)

    def parse_value(self, text: str) -> Any:
        """Parse the text into a value.

        :param str text: the text to parse
        :return: value
        """
        return self.child_tf.parse(text)

    def render_value(self, value: Any) -> str:
        """Render the value into text.

        :param value: the value to render
        :return: text
        :rtype: str
        """
        return self.child_tf.render(value)

    @override
    def pack(self, items: list[Any]) -> dict[Any, Any]:
        """Pack the key-value pairs into a dict."""
        return dict(items)

    @override
    def unpack(self, container: Any) -> Any:
        """Unpack the key-value pairs from a mapping."""
        return container.items()


class UnionT(Transformer[Any]):
    """Transformer that uses the first transformer that succeeds."""

    def __init__(self, *tfs: Transformer[Any], **kwargs: Any) -> None:
        """Create the union of the given transformers."""
        super().__init__(**kwargs)
        self.transformers = tfs

    @override
    def parse(self, text: str) -> Any:
        """Parse the text with the first transformer that can parse it."""
        errors: list[str] = []
        for tf in self.transformers:
            try:
                return tf.parse(text)
            except Exception as e:  # noqa: PERF203, BLE001 try the next one
                errors.append(f'{tf.__class__.__qualname__}=>{e!r}')
        msg = (
            'no transformer in the union could '
            'parse the text, resulting in the '
            'following errors: '
            f'{utils.friendly_join(errors)}'
        )
        raise exceptions.ParsingError(msg)

    @override
    def render(self, value: Any) -> str:
        """Render the value with the first transformer that can render it."""
        errors: list[str] = []
        for tf in self.transformers:
            try:
                return tf.render(value)
            except Exception as e:  # noqa: PERF203, BLE001 try the next one
                errors.append(f'{tf.__class__.__qualname__}=>{e!r}')
        msg = (
            'no transformer in the union could '
            'render the value, resulting in the '
            'following errors: '
            f'{utils.friendly_join(errors)}'
        )
        raise exceptions.RenderingError(msg)
