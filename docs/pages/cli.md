# Command line

The `tsplib95` program prints a table of header values, one row per problem
file. It needs the `cli` extra (see {doc}`installation`).

The examples set `PAGER=cat` because the table is sent through a pager. Those
that read `archives/problems/` run from the repository root; these files are in
the repository, not in the installed package.

## `summarize`

```console
$ PAGER=cat tsplib95 summarize archives/problems/tsp/gr17.tsp archives/problems/atsp/br17.atsp archives/problems/tsp/burma14.tsp
Loading files
file                                 DIMENSION  TYPE    EDGE_WEIGHT_TYPE    EDGE_WEIGHT_FORMAT
---------------------------------  -----------  ------  ------------------  --------------------
archives/problems/atsp/br17.atsp            17  ATSP    EXPLICIT            FULL_MATRIX
archives/problems/tsp/burma14.tsp           14  TSP     GEO                 FUNCTION
archives/problems/tsp/gr17.tsp              17  TSP     EXPLICIT            LOWER_DIAG_ROW
```

Rows are sorted by path, whatever the order of the arguments, and a path given
twice appears once. In a terminal, a progress bar follows `Loading files`. With
no files the command prints nothing.

## Choosing columns

Repeat `-c` (or `--column`) to replace the four default columns. A cell is
empty when the file does not set that value, or when no field has that name:

```console
$ PAGER=cat tsplib95 summarize -c NAME -c DIMENSION -c CAPACITY -c NOPE archives/problems/tsp/gr17.tsp archives/problems/vrp/att48.vrp
Loading files
file                             NAME      DIMENSION    CAPACITY  NOPE
-------------------------------  ------  -----------  ----------  ------
archives/problems/tsp/gr17.tsp   gr17             17
archives/problems/vrp/att48.vrp  att48            48          15
```

Columns are TSPLIB keywords by default (`--by-keyword`). With `--by-name` they
are Python attribute names (see {doc}`keywords`), and the default
columns are shown in that form:

```console
$ PAGER=cat tsplib95 summarize --by-name archives/problems/tsp/gr17.tsp
Loading files
file                              dimension  type    edge_weight_type    edge_weight_format
------------------------------  -----------  ------  ------------------  --------------------
archives/problems/tsp/gr17.tsp           17  TSP     EXPLICIT            LOWER_DIAG_ROW
```

Names are case-sensitive and must match the mode. A mismatch is not reported;
the column is just empty:

```console
$ PAGER=cat tsplib95 summarize -c dimension archives/problems/tsp/burma14.tsp
Loading files
file                               dimension
---------------------------------  -----------
archives/problems/tsp/burma14.tsp
```

## Files that fail

A file that raises {class}`~tsplib.exceptions.ParsingError` is reported and
left out of the table. This run is in a directory holding a copy of `gr17.tsp`
and a `bad.tsp` that contains the line `DIMENSION: three`:

```console
$ PAGER=cat tsplib95 summarize bad.tsp gr17.tsp
Loading files

bad.tsp: IntegerField(DIMENSION): func transformer error: invalid literal for int() with base 10: 'three'
file        DIMENSION  TYPE    EDGE_WEIGHT_TYPE    EDGE_WEIGHT_FORMAT
--------  -----------  ------  ------------------  --------------------
gr17.tsp           17  TSP     EXPLICIT            LOWER_DIAG_ROW
```

The exit status is still 0, and the report goes to standard output, so it ends
up in a redirected table too.

Any other exception stops the whole run with a traceback and exit status 1, and
no table is printed. A missing file does this:

```console
$ PAGER=cat tsplib95 summarize archives/problems/tsp/gr17.tsp nope.tsp
Loading files
Traceback (most recent call last):
  ...
FileNotFoundError: [Errno 2] No such file or directory: 'nope.tsp'
```

So do the load failures that are not `TsplibError`, listed in {doc}`errors`.
That includes every file with `EDGE_WEIGHT_TYPE: SPECIAL`, since the command
has no way to pass a distance function.

A directory argument is rejected before any file is loaded, with a usage error
and exit status 2.
