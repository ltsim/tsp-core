"""Regression tests for saving, matrices, fixed edges and the summary."""

import pytest
from click.testing import CliRunner

from tsplib import exceptions, load, parse
from tsplib.cli import cli, get_tabular_data

FIXED = """NAME: t3
TYPE: TSP
DIMENSION: 3
EDGE_WEIGHT_TYPE: EUC_2D
NODE_COORD_SECTION
1 0 0
2 0 1
3 1 0
FIXED_EDGES_SECTION
2 1
-1
EOF
"""


@pytest.mark.parametrize('end', ['EOF', 'EOF  ', 'EOF\n'])
def test_eof_with_or_without_newline(end):
    problem = parse(f'NAME: x\n{end}')

    assert problem.name == 'x'


def test_saved_problem_loads_again(tmp_path):
    problem = parse(FIXED)
    path = tmp_path / 't3.tsp'
    problem.save(path)

    assert load(path).as_name_dict() == problem.as_name_dict()


def test_fixed_edges_are_marked_in_either_direction():
    graph = parse(FIXED).get_graph()

    assert graph.edges[1, 2]['is_fixed'] is True
    assert graph.edges[1, 3]['is_fixed'] is False


@pytest.mark.parametrize(
    ('by_keyword', 'column'),
    [(True, 'DIMENSION'), (False, 'dimension')],
)
def test_summary_leaves_unset_values_empty(by_keyword, column):
    files = {'t3': parse(FIXED)}

    header, rows = get_tabular_data(files, by_keyword=by_keyword)

    assert header[1] == column
    assert rows == [['t3', 3, 'TSP', 'EUC_2D', None]]


@pytest.mark.parametrize('option', ['--by-keyword', '--by-name'])
def test_summarize_command_with_a_missing_column(tmp_path, option):
    path = tmp_path / 't3.tsp'
    path.write_text(FIXED)

    result = CliRunner().invoke(cli, ['summarize', option, str(path)])

    assert result.exit_code == 0, result.output
    assert 'EUC_2D' in result.output


@pytest.mark.parametrize(
    ('dimension', 'section', 'rows'),
    [
        (3, '1\n5 6', [[1], [5, 6]]),
        (4, '2\n5 6\n7 8 9', [[2], [5, 6], [7, 8, 9]]),
    ],
)
def test_short_first_row_is_not_taken_for_a_dimension_row(
    dimension, section, rows
):
    problem = parse(
        f'DIMENSION: {dimension}\nEDGE_WEIGHT_TYPE: EXPLICIT\n'
        f'EDGE_WEIGHT_FORMAT: LOWER_ROW\nEDGE_WEIGHT_SECTION\n{section}\nEOF'
    )

    assert problem.edge_weights == rows
    assert problem.get_weight(1, 0) == rows[0][0]


def test_failed_save_keeps_the_existing_file(tmp_path):
    path = tmp_path / 'keep.tsp'
    path.write_text('old content')
    problem = parse(FIXED)
    problem.tours = 5

    with pytest.raises((exceptions.RenderingError, TypeError)):
        problem.save(path)

    assert path.read_text() == 'old content'
