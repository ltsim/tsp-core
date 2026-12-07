import pytest

from tsplib import exceptions as E
from tsplib import fields as F


@pytest.fixture
def field():
    return F.EdgeDataField('foo')


@pytest.mark.parametrize(
    ('text', 'value', 'exc'),
    [
        ('1 2\n2 3\n-1', [[1, 2], [2, 3]], None),
        ('1 2\n2 x\n-1', [(1, 2), (2, 3)], E.ParsingError),
        ('1 2 3 -1\n2 3 -1\n-1', {1: [2, 3], 2: [3]}, None),
        ('1 x 3\n2 3\n-1', {1: [2, 3], 2: [3]}, E.ParsingError),
    ],
)
def test_parse(field, text, value, exc):
    if exc:
        with pytest.raises(exc):
            field.parse(text)
    else:
        assert field.parse(text) == value
