# TSPLIB and citing

## What TSPLIB is

The [TSPLIB site](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/),
maintained at Universität Heidelberg, describes it as "a library of sample
instances for the TSP (and related problems) from various sources and of
various types". It carries instances for the symmetric and asymmetric
travelling salesman problem (TSP, ATSP), the Hamiltonian cycle problem (HCP),
the sequential ordering problem (SOP) and capacitated vehicle routing (CVRP).
The site noted on 1 January 2013 that no further instances were intended to be
added, except for the Hamiltonian cycle problem.

TSPLIB95 also names the text format those instances use. Gerhard Reinelt's
[TSPLIB 95 documentation](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/tsp95.pdf)
defines it, and {doc}`keywords` and {doc}`edge-weights` describe how this
library reads it.

## Getting the instances

The repository keeps copies under `archives/problems/`. They are not part of
the installed package. The originals are on the
[TSPLIB site](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/).

## Citing TSPLIB

If your work uses TSPLIB instances, cite the library's article:

> Reinelt, G. (1991). TSPLIB—A Traveling Salesman Problem Library.
> *ORSA Journal on Computing*, 3(4), 376–384.
> <https://doi.org/10.1287/ijoc.3.4.376>

```bibtex
@article{Reinelt1991TSPLIB,
  author  = {Reinelt, Gerhard},
  title   = {{TSPLIB}---A Traveling Salesman Problem Library},
  journal = {ORSA Journal on Computing},
  volume  = {3},
  number  = {4},
  pages   = {376--384},
  year    = {1991},
  doi     = {10.1287/ijoc.3.4.376}
}
```

For the file format itself, cite the documentation. It states no publication
year:

```bibtex
@misc{ReineltTSPLIB95,
  author       = {Reinelt, Gerhard},
  title        = {{TSPLIB} 95},
  howpublished = {Universit{\"a}t Heidelberg,
                  Institut f{\"u}r Angewandte Mathematik},
  url          = {https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/tsp95.pdf}
}
```

## Where this library comes from

tsp-core is a fork of [rhgrant10/tsplib95](https://github.com/rhgrant10/tsplib95),
written by Robert Grant and released under the Apache License 2.0. See
{doc}`authors` and {doc}`history`.
