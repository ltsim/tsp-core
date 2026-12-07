"""The version is written by hand in two places; keep them in step."""

from importlib.metadata import version

import tsplib


def test_version_matches_the_package_metadata():
    assert tsplib.__version__ == version('tsp-core')
