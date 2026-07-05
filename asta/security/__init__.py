"""Security package — Security-focused AST visitors.

Auto-discovers all PatternVisitor subclasses in this package.
All security rules use severity='error' or severity='warning'.
"""



from asta.core import PatternVisitor, discover_patterns





def get_all_security_rules() -> list[type[PatternVisitor]]:

    """Return all discovered security rule classes."""

    return discover_patterns("asta.security", PatternVisitor)





__all__ = ["get_all_security_rules"]
