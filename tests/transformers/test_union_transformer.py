from unittest import mock

import pytest

from tsplib import exceptions as E
from tsplib import transformers as T

FOO = object()
BAR = object()


@pytest.mark.parametrize(
    ('kw1', 'kw2', 'value', 'exc'),
    [
        ({'return_value': FOO}, {'return_value': BAR}, FOO, None),
        ({'side_effect': Exception()}, {'return_value': BAR}, BAR, None),
        ({'return_value': FOO}, {'side_effect': Exception()}, FOO, None),
        (
            {'side_effect': Exception()},
            {'side_effect': Exception()},
            None,
            E.ParsingError,
        ),
    ],
)
def test_parse(kw1, kw2, value, exc):
    tf = T.UnionT(
        mock.Mock(parse=mock.Mock(**kw1)), mock.Mock(parse=mock.Mock(**kw2))
    )
    if exc:
        with pytest.raises(exc):
            tf.parse('text')
    else:
        assert tf.parse('text') == value


@pytest.mark.parametrize(
    ('kw1', 'kw2', 'text', 'exc'),
    [
        ({'return_value': 'foo'}, {'return_value': 'bar'}, 'foo', None),
        ({'side_effect': Exception()}, {'return_value': 'bar'}, 'bar', None),
        ({'return_value': 'foo'}, {'side_effect': Exception()}, 'foo', None),
        (
            {'side_effect': Exception()},
            {'side_effect': Exception()},
            None,
            E.RenderingError,
        ),
    ],
)
def test_render(kw1, kw2, text, exc):
    tf = T.UnionT(
        mock.Mock(render=mock.Mock(**kw1)), mock.Mock(render=mock.Mock(**kw2))
    )
    if exc:
        with pytest.raises(exc):
            tf.render(FOO)
    else:
        assert tf.render(FOO) == text
