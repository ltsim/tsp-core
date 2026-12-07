"""Top-level package for TSPLIB 95."""

__author__ = """Robert Grant"""
__email__ = 'rhgrant10@gmail.com'
__version__ = '0.8.1'


from . import (
    bisep,  # noqa: F401
    distances,  # noqa: F401
    exceptions,  # noqa: F401
    fields,  # noqa: F401
    loaders,
    matrix,  # noqa: F401
    models,  # noqa: F401
    transformers,  # noqa: F401
    utils,  # noqa: F401
)

# new style
parse = loaders.parse
load = loaders.load
read = loaders.read

# legacy
load_problem = loaders.load_problem
load_solution = loaders.load_solution
