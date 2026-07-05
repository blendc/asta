"""Transforms package — AST-to-AST modification patterns.

Auto-discovers all PatternTransformer subclasses in this package.
"""



from asta.core import PatternTransformer, discover_patterns





def get_all_transforms() -> list[type[PatternTransformer]]:

    """Return all discovered transformer classes."""

    return discover_patterns("asta.transforms", PatternTransformer)





__all__ = ["get_all_transforms"]
