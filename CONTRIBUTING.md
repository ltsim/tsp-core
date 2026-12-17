# Contributing

Contributions are welcome, and they are greatly appreciated! Every little bit
helps, and credit will always be given.

You can contribute in many ways:

## Types of Contributions

### Report Bugs

Report bugs at https://github.com/ltsim/tsp-core/issues (or at the original repository, https://github.com/rhgrant10/tsplib95/issues, for upstream issues).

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

The best way to send feedback is to file an issue at https://github.com/ltsim/tsp-core/issues.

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
   $ uv run ruff check src tests
   $ uv run ruff format --check src tests
   $ uv run ty check
   $ uv run pytest
   $ uv run --group docs sphinx-build -W --keep-going -b doctest docs docs/_build/doctest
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

## Releasing

For maintainers. Publishing to PyPI is done by the `Release` workflow, never
from a laptop. PyPI accepts each version only once.

1. On a branch, set the new version and add an entry to CHANGELOG.md:

   ```console
   $ uv version --bump patch  # or minor, major
   ```

   Set the same version in `src/tsplib/__init__.py`; a test checks that they
   match.

2. Open a pull request and merge it once the checks pass.
3. When the checks on `master` have passed, tag that commit and push the tag:

   ```console
   $ git switch master && git pull
   $ git tag v$(uv version --short)
   $ git push origin v$(uv version --short)
   ```

4. Once the build job has passed, approve the `pypi` environment in the
   workflow run. Nothing is uploaded until then.

The documentation is published separately, on every push to `master`.
