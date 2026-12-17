"""Square and triangular matrices of numbers."""

from __future__ import annotations

from typing import TYPE_CHECKING

from typing_extensions import override

from . import utils

if TYPE_CHECKING:
    from collections.abc import Iterable


class Matrix:
    """A square matrix created from a list of numbers.

    Elements are accessible using matrix notation. Negative indexing is not
    allowed.

    :param list numbers: the elements of the matrix
    :param int size: the width (also height) of the matrix
    :param int min_index: the minimum index
    """

    def __init__(
        self,
        numbers: Iterable[float],
        size: int,
        min_index: int = 0,
    ) -> None:
        """Create a matrix from its elements, size and minimum index."""
        self.numbers: list[float] = list(numbers)
        self.size = size
        self.min_index = min_index

    def __getitem__(self, key: tuple[int, int]) -> float:
        """Return the element at the given (row, column) key."""
        return self.value_at(*key)

    def value_at(self, i: int, j: int) -> float:
        """Get the element at row *i* and column *j*.

        :param int i: row
        :param int j: column
        :return: value of element at (i,j)
        """
        i -= self.min_index
        j -= self.min_index
        if not self.is_valid_row_column(i, j):
            msg = f'({i}, {j}) is out of bonuds'
            raise IndexError(msg)
        index = self.get_index(i, j)
        return self.numbers[index]

    def is_valid_row_column(self, i: int, j: int) -> bool:
        """Return True if (i,j) is a row and column within the matrix.

        :param int i: row
        :param int j: column
        :return: whether (i,j) is within the bounds of the matrix
        :rtype: bool
        """
        return 0 <= i < self.size and 0 <= j < self.size

    def get_index(self, i: int, j: int) -> int:
        """Return the linear index for the element at (i,j).

        :param int i: row
        :param int j: column
        :return: linear index for element (i,j)
        :rtype: int
        """
        raise NotImplementedError


class FullMatrix(Matrix):
    """A complete square matrix.

    :param list numbers: the elements of the matrix
    :param int size: the width (also height) of the matrix
    :param int min_index: the minimum index
    """

    @override
    def get_index(self, i: int, j: int) -> int:
        """Return the linear index for the element at (i,j)."""
        return i * self.size + j


class HalfMatrix(Matrix):
    """A triangular half-matrix.

    :param list numbers: the elements of the matrix
    :param int size: the width (also height) of the matrix
    :param int min_index: the minimum index
    """

    #: True if the half-matrix includes the diagonal
    has_diagonal = True

    if TYPE_CHECKING:

        def _fix_indices(self, i: int, j: int) -> tuple[int, int]:
            """Map (i,j) onto the stored triangle; defined by subclasses."""
            ...

    @override
    def value_at(self, i: int, j: int) -> float:
        """Get the element at row *i* and column *j*."""
        if i == j and not self.has_diagonal:
            return 0
        i, j = self._fix_indices(i, j)
        return super().value_at(i, j)


class UpperDiagRow(HalfMatrix):
    """Upper-triangular matrix that includes the diagonal.

    :param list numbers: the elements of the matrix
    :param int size: the width (also height) of the matrix
    :param int min_index: the minimum index
    """

    has_diagonal = True

    @override
    def _fix_indices(self, i: int, j: int) -> tuple[int, int]:
        """Map (i,j) onto the stored upper triangle."""
        i, j = (j, i) if i > j else (i, j)
        if not self.has_diagonal:
            j -= 1
        return i, j

    @override
    def get_index(self, i: int, j: int) -> int:
        """Return the linear index for the element at (i,j)."""
        n = self.size - int(not self.has_diagonal)
        return utils.integer_sum(n, n - i) + (j - i)


class LowerDiagRow(HalfMatrix):
    """Lower-triangular matrix that includes the diagonal.

    :param list numbers: the elements of the matrix
    :param int size: the width (also height) of the matrix
    :param int min_index: the minimum index
    """

    has_diagonal = True

    @override
    def _fix_indices(self, i: int, j: int) -> tuple[int, int]:
        """Map (i,j) onto the stored lower triangle."""
        i, j = (j, i) if i < j else (i, j)
        if not self.has_diagonal:
            i -= 1
        return i, j

    @override
    def get_index(self, i: int, j: int) -> int:
        """Return the linear index for the element at (i,j)."""
        return utils.integer_sum(i) + j


class UpperRow(UpperDiagRow):
    """Upper-triangular matrix that does not include the diagonal.

    :param list numbers: the elements of the matrix
    :param int size: the width (also height) of the matrix
    :param int min_index: the minimum index
    """

    has_diagonal = False


class LowerRow(LowerDiagRow):
    """Lower-triangular matrix that does not include the diagonal.

    :param list numbers: the elements of the matrix
    :param int size: the width (also height) of the matrix
    :param int min_index: the minimum index
    """

    has_diagonal = False


class UpperCol(LowerRow):
    """Upper-triangular matrix stored by column, without the diagonal."""


class LowerCol(UpperRow):
    """Lower-triangular matrix stored by column, without the diagonal."""


class UpperDiagCol(LowerDiagRow):
    """Upper-triangular matrix stored by column, with the diagonal."""


class LowerDiagCol(UpperDiagRow):
    """Lower-triangular matrix stored by column, with the diagonal."""


TYPES: dict[str, type[Matrix]] = {
    'FULL_MATRIX': FullMatrix,
    'UPPER_DIAG_ROW': UpperDiagRow,
    'UPPER_ROW': UpperRow,
    'LOWER_DIAG_ROW': LowerDiagRow,
    'LOWER_ROW': LowerRow,
    'UPPER_DIAG_COL': UpperDiagCol,
    'UPPER_COL': UpperCol,
    'LOWER_DIAG_COL': LowerDiagCol,
    'LOWER_COL': LowerCol,
}
