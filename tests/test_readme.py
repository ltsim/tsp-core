"""Run the README examples, so that they cannot drift from the library."""

import doctest
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent


@pytest.mark.skipif(
    not (ROOT / 'archives').is_dir(),
    reason='the sample problems are not part of the source distribution',
)
def test_readme_examples(monkeypatch):
    monkeypatch.chdir(ROOT)
    text = (ROOT / 'README.md').read_text(encoding='utf-8')
    source = '\n'.join(re.findall(r'```pycon\n(.*?)```', text, re.DOTALL))
    test = doctest.DocTestParser().get_doctest(
        source, {}, 'README', 'README.md', 0
    )

    result = doctest.DocTestRunner(optionflags=doctest.ELLIPSIS).run(test)

    assert result.attempted > 0
    assert result.failed == 0
