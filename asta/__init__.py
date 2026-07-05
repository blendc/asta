"""asta — AST Pattern Cookbook for Python.

A collection of reusable AST visitors, transformations, and analysis patterns.
Think "Design Patterns, but for AST."
"""



__version__ = "0.1.0"



from asta.core import Match, PatternVisitor, PatternTransformer, parse_file, run_visitors



__all__ = [

    "Match",

    "PatternVisitor",

    "PatternTransformer",

    "parse_file",

    "run_visitors",

]
