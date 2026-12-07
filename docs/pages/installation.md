# Installation

This fork is distributed as `tsp-core` and is imported as `tsplib`. It
requires Python 3.10 or newer.

```{note}
`pip install tsplib95` installs the original upstream project, not this fork.
```

## From PyPI

```console
$ pip install tsp-core
```

The `tsplib95` command-line program needs the `cli` extra:

```console
$ pip install "tsp-core[cli]"
```

## From sources

Clone the [repository](https://github.com/ltsim/tsp-core), then install your
copy:

```console
$ git clone https://github.com/ltsim/tsp-core
$ cd tsp-core
$ pip install .
```
