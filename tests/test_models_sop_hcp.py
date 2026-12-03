# -*- coding: utf-8 -*-
"""Regression tests for HCP edge lists and the SOP matrix prefix."""

from tsplib95 import parse

HCP = """NAME: c4
TYPE: HCP
DIMENSION: 4
EDGE_DATA_FORMAT: EDGE_LIST
EDGE_DATA_SECTION
1 2
2 3
3 4
4 1
-1
EOF
"""

SOP = """NAME: s3
TYPE: SOP
DIMENSION: 3
EDGE_WEIGHT_TYPE: EXPLICIT
EDGE_WEIGHT_FORMAT: FULL_MATRIX
EDGE_WEIGHT_SECTION
3
0 1 2
-1 0 3
-1 -1 0
EOF
"""


def test_hcp_edge_list_parses_as_pairs():
    problem = parse(HCP)

    assert problem.edge_data == [[1, 2], [2, 3], [3, 4], [4, 1]]


def test_sop_matrix_prefix_is_dropped():
    problem = parse(SOP)

    assert problem.edge_weights == [[0, 1, 2], [-1, 0, 3], [-1, -1, 0]]
