from pathlib import Path

import pytest


@pytest.fixture(scope='module')
def read_problem_text():
    def read(relpath):
        return (Path(__file__).parent / relpath).read_text()

    return read


@pytest.fixture(scope='module')
def get_problem_filepath():
    def make_path(relpath):
        return str(Path(__file__).parent / relpath)

    return make_path
