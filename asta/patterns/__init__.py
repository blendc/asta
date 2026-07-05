"""Patterns package — Design pattern detection.

Auto-discovers all PatternVisitor subclasses in this package.
"""



from asta.core import PatternVisitor, discover_patterns





def get_all_patterns() -> list[type[PatternVisitor]]:

    """Return all discovered pattern detector classes."""

    return discover_patterns("asta.patterns", PatternVisitor)





__all__ = ["get_all_patterns"]
