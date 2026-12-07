# tsp-core

[![PyPI](https://img.shields.io/pypi/v/tsp-core?style=flat-square)](https://pypi.org/project/tsp-core/)
[![CI](https://img.shields.io/github/actions/workflow/status/ltsim/tsp-core/ci.yml?branch=master&label=CI&style=flat-square)](https://github.com/ltsim/tsp-core/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/github/actions/workflow/status/ltsim/tsp-core/docs.yml?branch=master&label=Docs&style=flat-square)](https://ltsim.github.io/tsp-core/)
[![Python 3.10-3.15](https://img.shields.io/badge/python-3.10--3.15-blue?style=flat-square)](https://github.com/ltsim/tsp-core/blob/master/pyproject.toml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue?style=flat-square)](https://github.com/ltsim/tsp-core/blob/master/LICENSE.md)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json&style=flat-square)](https://github.com/astral-sh/ruff)
[![Checked with mypy: strict](https://img.shields.io/badge/mypy-strict-blue?style=flat-square)](https://mypy-lang.org/)

Read, write and convert TSPLIB95 files in Python.

[TSPLIB](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/) is a library
of benchmark instances for the travelling salesman problem and its relatives,
and TSPLIB95 is the text format they use. tsp-core parses that format into a
Python object, computes edge weights the way the format defines them, turns a
problem into a [networkx](https://networkx.org/) graph and writes it back out.

It is a fork of [rhgrant10/tsplib95](https://github.com/rhgrant10/tsplib95).
The distribution is called `tsp-core`, you `import tsplib`, and the command-line
program is `tsplib95`.

## Features

- Load from a path, an open file or a string, and save or render back to text
- Reads every keyword and data section of the TSPLIB95 standard (see the
  [differences from the specification](https://ltsim.github.io/tsp-core/pages/limitations.html))
- The standard's distance functions, explicit matrices in every layout, and
  your own function for `SPECIAL` problems
- Conversion to `networkx.Graph` or `DiGraph`, with coordinates, demands,
  depots and fixed edges
- Custom fields and problem classes for non-standard files
- Type annotations (`py.typed`), checked with strict mypy

## Installation

Python 3.10 or newer, on CPython or PyPy (3.10 and 3.11). Note that `pip install tsplib95` installs the
original project, not this one.

```console
$ pip install tsp-core
```

For the command-line program, add the `cli` extra:

```console
$ pip install "tsp-core[cli]"
```

## Quickstart

The sample files used here are in this repository under `archives/problems/`,
not in the installed package.

```pycon
>>> import tsplib
>>> problem = tsplib.load('archives/problems/tsp/gr17.tsp')
>>> problem.name, problem.dimension, problem.edge_weight_type
('gr17', 17, 'EXPLICIT')
>>> problem.get_weight(0, 1)
633
>>> graph = problem.get_graph()
>>> graph.number_of_nodes()
17
>>> graph.edges[0, 1]['weight']
633
```

Problems with coordinates compute their weights on demand, and tours from
`.opt.tour` files can be measured against them:

```pycon
>>> problem = tsplib.load('archives/problems/tsp/gr666.tsp')
>>> best = tsplib.load('archives/problems/tour/gr666.opt.tour')
>>> problem.trace_tours(best.tours)
[294358]
```

Parse a string, change it and write it out again:

```pycon
>>> problem = tsplib.parse('NAME: demo\nTYPE: TSP\nDIMENSION: 2\n'
...                        'EDGE_WEIGHT_TYPE: EUC_2D\n'
...                        'NODE_COORD_SECTION\n1 0 0\n2 3 4\nEOF\n')
>>> problem.get_weight(1, 2)
5
>>> problem.comment = 'two cities'
>>> print(problem.render())
NAME: demo
COMMENT: two cities
TYPE: TSP
DIMENSION: 2
EDGE_WEIGHT_TYPE: EUC_2D
NODE_COORD_SECTION:
1 0 0
2 3 4
EOF
```

Use `problem.save(path)` to write a file.

## Documentation

<https://ltsim.github.io/tsp-core/>: quickstart, guides, the format reference,
extending the parser and the API.

## Development

The project uses [uv](https://docs.astral.sh/uv/):

```console
$ uv sync
$ make lint typecheck test
```

See [CONTRIBUTING.md](https://github.com/ltsim/tsp-core/blob/master/CONTRIBUTING.md).

## Citing TSPLIB

If your work uses TSPLIB instances, cite:

> Reinelt, G. (1991). TSPLIB—A Traveling Salesman Problem Library.
> *ORSA Journal on Computing*, 3(4), 376–384.
> <https://doi.org/10.1287/ijoc.3.4.376>

[BibTeX entries](https://ltsim.github.io/tsp-core/pages/background.html) are in
the documentation.

## Credits and license

Written by Robert Grant and [contributors](https://github.com/ltsim/tsp-core/blob/master/AUTHORS.md).
Released under the [Apache License 2.0](https://github.com/ltsim/tsp-core/blob/master/LICENSE.md).
