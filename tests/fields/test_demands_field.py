import pytest

from tsplib import exceptions as E
from tsplib import fields as F


@pytest.fixture
def field():
    return F.DemandsField('foo')


@pytest.mark.parametrize(
    ('text', 'value', 'exc'),
    [
        ('1 2', {1: 2}, None),
        ('1 2\n2 3', {1: 2, 2: 3}, None),
        ('2 x 0', None, E.ParsingError),
    ],
)
def test_parse(field, text, value, exc):
    if exc:
        with pytest.raises(exc):
            field.parse(text)
    else:
        assert field.parse(text) == value
