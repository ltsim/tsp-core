"""Console script for tsplib95."""

from __future__ import annotations

from typing import TYPE_CHECKING

try:
    import click
    from tabulate import tabulate
except (
    ImportError
) as exc:  # pragma: no cover - exercised only without the extra
    message = (
        'the tsplib95 CLI needs the optional dependencies: '
        "pip install 'tsp-core[cli]'"
    )
    raise SystemExit(message) from exc

from . import exceptions, loaders

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Mapping, Sequence

    from .models import Problem

DEFAULT_COLUMNS = [
    'DIMENSION',
    'TYPE',
    'EDGE_WEIGHT_TYPE',
    'EDGE_WEIGHT_FORMAT',
]


def load(filepaths: Iterable[str]) -> dict[str, Problem]:
    """Load each problem file, reporting the ones that fail to parse."""
    files: dict[str, Problem] = {}
    with click.progressbar(
        filepaths, label='Loading files', show_pos=True, show_eta=True
    ) as bar:
        for filepath in bar:
            try:
                file = loaders.load(filepath)
            except exceptions.ParsingError as e:  # noqa: PERF203 one try per file is clearer
                error = f'\n{filepath}: {e}'
                click.secho(error, fg='red')
            else:
                files[filepath] = file

    return files


def get_tabular_data(
    files: Mapping[str, Problem],
    columns: Sequence[str] | None = None,
    by_keyword: bool = True,  # noqa: FBT001, FBT002 public signature
) -> tuple[list[str], list[list[object]]]:
    """Return a header and one row per file for the requested columns."""
    # the default columns are keywords; their field names are the lowercase
    columns = columns or [
        c if by_keyword else c.lower() for c in DEFAULT_COLUMNS
    ]

    def get_values(data: Mapping[str, object]) -> Iterator[object]:
        for column in columns:
            yield data.get(column)  # unset fields are absent: empty cell

    rows: list[list[object]] = []
    for filepath, file in files.items():
        values = get_values(file.as_dict(by_keyword=by_keyword))
        rows.append([filepath, *values])

    header = ['file', *columns]
    return header, rows


@click.group()
def cli() -> None:  # noqa: D103 a docstring would become the group's --help text
    pass


@cli.command()
@click.argument(
    'filepaths', nargs=-1, type=click.Path(dir_okay=False, readable=True)
)
@click.option('-c', '--column', 'columns', multiple=True)
@click.option('--by-keyword/--by-name', default=True)
def summarize(
    filepaths: tuple[str, ...],
    columns: tuple[str, ...],
    by_keyword: bool,  # noqa: FBT001 click passes this by keyword
) -> None:
    """Console script for tsplib95."""
    if not filepaths:
        return

    header, rows = get_tabular_data(
        load(filepaths), columns=columns, by_keyword=by_keyword
    )
    click.echo_via_pager(tabulate(sorted(rows), header))


if __name__ == '__main__':
    cli()
