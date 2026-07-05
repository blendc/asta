"""Visitors package — Read-only AST inspection patterns.

Auto-discovers all PatternVisitor subclasses in this package.
"""



from asta.core import PatternVisitor, discover_patterns





def get_all_visitors() -> list[type[PatternVisitor]]:

    """Return all discovered visitor classes."""

    return discover_patterns("asta.visitors", PatternVisitor)





__all__ = ["get_all_visitors"]
