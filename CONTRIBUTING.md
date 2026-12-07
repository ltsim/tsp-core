# Contributing

Contributions are welcome, and they are greatly appreciated! Every little bit
helps, and credit will always be given.

You can contribute in many ways:

## Types of Contributions

### Report Bugs

Report bugs at https://github.com/rhgrant10/tsplib95/issues.

If you are reporting a bug, please include:

* Your operating system name and version.
* Any details about your local setup that might be helpful in troubleshooting.
* Detailed steps to reproduce the bug.

### Fix Bugs

Look through the GitHub issues for bugs. Anything tagged with "bug" and "help
wanted" is open to whoever wants to implement it.

### Implement Features

Look through the GitHub issues for features. Anything tagged with "enhancement"
and "help wanted" is open to whoever wants to implement it.

### Write Documentation

tsp-core could always use more documentation, whether as part of the
official tsp-core docs, in docstrings, or even on the web in blog posts,
articles, and such.

### Submit Feedback

The best way to send feedback is to file an issue at https://github.com/rhgrant10/tsplib95/issues.

If you are proposing a feature:

* Explain in detail how it would work.
* Keep the scope as narrow as possible, to make it easier to implement.
* Remember that this is a volunteer-driven project, and that contributions
  are welcome :)

## Get Started!

Ready to contribute? Here's how to set up `tsp-core` for local development.

1. Fork the `tsp-core` repo on GitHub.
2. Clone your fork locally:

   ```console
   $ git clone git@github.com:your_name_here/tsp-core.git
   ```

3. Install [uv](https://docs.astral.sh/uv/), then create the virtualenv with
   your local copy and the development tools:

   ```console
   $ cd tsp-core/
   $ uv sync
   ```

4. Create a branch for local development:

   ```console
   $ git checkout -b name-of-your-bugfix-or-feature
   ```

   Now you can make your changes locally.

5. When you're done making changes, run the linter, the type checker and the
   tests, including on every supported Python version:

   ```console
   $ make lint
   $ make typecheck
   $ make test-all
   $ make doctest
   ```

6. Commit your changes and push your branch to GitHub:

   ```console
   $ git add .
   $ git commit -m "Your detailed description of your changes."
   $ git push origin name-of-your-bugfix-or-feature
   ```

7. Submit a pull request through the GitHub website.

## Pull Request Guidelines

Before you submit a pull request, check that it meets these guidelines:

1. The pull request should include tests.
2. If the pull request adds functionality, the docs should be updated. Put
   your new functionality into a function with a docstring, and add the
   feature to the list in README.md. Runnable examples in `docs/` go in
   `{doctest}` blocks.
3. The pull request should work for Python 3.10 to 3.15.

## Tips

To run a subset of tests:

```console
$ uv run pytest tests/test_models.py
```

## Deploying

A reminder for the maintainers on how to deploy.
Add an entry to HISTORY.md, then bump the version in `pyproject.toml`:

```console
$ uv version --bump patch # possible: major / minor / patch
```

Set the same version in `src/tsplib/__init__.py`, commit, tag and push. Then
build and upload to PyPI:

```console
$ make release
```
