## Summary

<!-- What does this change, and why? -->

## Related issues

<!-- For example "Closes #123". Delete this section if there are none. -->

## Type of change

- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change (existing code or files behave differently)
- [ ] Documentation
- [ ] Build, CI or maintenance

## Changes

-

## Breaking changes

<!-- What breaks and how to adapt. Write "None" if nothing does. -->

## Testing

<!-- How did you check it? Include anything you could not test. -->

## Checklist

- [ ] `uv run ruff check src tests` and `uv run ruff format --check src tests` pass
- [ ] `uv run ty check` passes
- [ ] `uv run pytest` passes, and new or fixed behaviour has a test
- [ ] `uv run --group docs sphinx-build -W --keep-going -b doctest docs docs/_build/doctest` passes, if documentation or public behaviour changed
- [ ] Documentation is updated, if public behaviour changed
- [ ] `CHANGELOG.md` has an entry, if users will notice the change
