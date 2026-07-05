"""Core base classes and utilities for asta.

This module provides the foundation that all patterns build on:
- Match: A single finding from a visitor
- PatternVisitor: Base class for read-only AST inspection
- PatternTransformer: Base class for AST-to-AST modifications
- Utility functions for parsing and running patterns
"""



from __future__ import annotations



import ast

import importlib

import inspect

import pkgutil

import textwrap

from dataclasses import dataclass, field

from pathlib import Path

from typing import Type





@dataclass

class Match:

    """A single finding from a visitor.

    Attributes:
        file: Path to the source file.
        line: Line number (1-indexed).
        col: Column offset (0-indexed).
        node_type: AST node type name (e.g. 'Call', 'FunctionDef').
        name: Name of the matched element (e.g. function name, variable name).
        message: Human-readable description of the finding.
        severity: One of 'info', 'warning', 'error'.
        context: Optional source line snippet for display.
        category: Optional category for grouping (e.g. 'security', 'style').
        metadata: Optional dict of extra data specific to the pattern.
    """



    file: str

    line: int

    col: int

    node_type: str

    name: str

    message: str

    severity: str = "info"

    context: str = ""

    category: str = ""

    metadata: dict = field(default_factory=dict)



    def to_dict(self) -> dict:

        """Convert to a plain dictionary for JSON serialization."""

        return {

            "file": self.file,

            "line": self.line,

            "col": self.col,

            "node_type": self.node_type,

            "name": self.name,

            "message": self.message,

            "severity": self.severity,

            "context": self.context,

            "category": self.category,

            "metadata": self.metadata,

        }





class PatternVisitor(ast.NodeVisitor):

    """Base class for all read-only pattern visitors.

    Subclasses implement visit_* methods to find patterns in ASTs.
    All findings are collected in self.matches as Match objects.

    Usage:
        class FindEval(PatternVisitor):
            name = "find-eval"
            description = "Detects eval() calls."

            def visit_Call(self, node):
                if isinstance(node.func, ast.Name) and node.func.id == "eval":
                    self.add_match(node, name="eval", message="eval() call found")
                self.generic_visit(node)
    """



    name: str = "unnamed"

    description: str = ""

    category: str = ""



    def __init__(self, filename: str = "<unknown>", source_lines: list[str] | None = None):

        self.filename = filename

        self.source_lines = source_lines or []

        self.matches: list[Match] = []



    def add_match(

        self,

        node: ast.AST,

        name: str,

        message: str,

        severity: str = "info",

        **kwargs,

    ) -> Match:

        """Record a finding.

        Args:
            node: The AST node that triggered the match.
            name: Name of the matched element.
            message: Human-readable description.
            severity: One of 'info', 'warning', 'error'.
            **kwargs: Extra fields to set on the Match.

        Returns:
            The created Match object.
        """

        context = ""

        if self.source_lines and hasattr(node, "lineno"):

            line_idx = node.lineno - 1

            if 0 <= line_idx < len(self.source_lines):

                context = self.source_lines[line_idx].rstrip()



        match = Match(

            file=self.filename,

            line=getattr(node, "lineno", 0),

            col=getattr(node, "col_offset", 0),

            node_type=type(node).__name__,

            name=name,

            message=message,

            severity=severity,

            context=context,

            category=self.category or self.__class__.__name__,

            **kwargs,

        )

        self.matches.append(match)

        return match



    def run(self, tree: ast.AST) -> list[Match]:

        """Visit the tree and return all matches."""

        self.visit(tree)

        return self.matches



    def reset(self):

        """Clear all matches for reuse."""

        self.matches.clear()





class PatternTransformer(ast.NodeTransformer):

    """Base class for AST-to-AST transformations.

    Subclasses implement visit_* methods to modify AST nodes.
    Tracks all changes made for reporting.

    Usage:
        class RemovePrint(PatternTransformer):
            name = "remove-print"
            description = "Removes all print() calls."

            def visit_Expr(self, node):
                if (isinstance(node.value, ast.Call)
                    and isinstance(node.value.func, ast.Name)
                    and node.value.func.id == "print"):
                    self.add_change(node, "Removed print() call")
                    return None  # Remove the node
                return self.generic_visit(node)
    """



    name: str = "unnamed"

    description: str = ""



    def __init__(self):

        self.changes: list[dict] = []



    def add_change(self, node: ast.AST, description: str):

        """Record a change made to the AST."""

        self.changes.append({

            "line": getattr(node, "lineno", 0),

            "col": getattr(node, "col_offset", 0),

            "node_type": type(node).__name__,

            "description": description,

        })



    def run(self, tree: ast.AST) -> ast.AST:

        """Transform the tree and return the modified tree."""

        new_tree = self.visit(tree)

        ast.fix_missing_locations(new_tree)

        return new_tree



    def reset(self):

        """Clear all changes for reuse."""

        self.changes.clear()





                                                                             

                   

                                                                             





def parse_file(filepath: str | Path) -> tuple[ast.AST, list[str]]:

    """Parse a Python file and return (AST, source_lines).

    Args:
        filepath: Path to the Python file.

    Returns:
        Tuple of (parsed AST module, list of source lines).

    Raises:
        FileNotFoundError: If the file doesn't exist.
        SyntaxError: If the file has invalid Python syntax.
    """

    filepath = Path(filepath)

    source = filepath.read_text(encoding="utf-8")

    source_lines = source.splitlines()

    tree = ast.parse(source, filename=str(filepath))

    return tree, source_lines





def parse_source(source: str, filename: str = "<string>") -> tuple[ast.AST, list[str]]:

    """Parse a Python source string and return (AST, source_lines).

    Args:
        source: Python source code string.
        filename: Optional filename for error messages.

    Returns:
        Tuple of (parsed AST module, list of source lines).
    """

    source = textwrap.dedent(source)

    source_lines = source.splitlines()

    tree = ast.parse(source, filename=filename)

    return tree, source_lines





def run_visitors(

    tree: ast.AST,

    visitors: list[PatternVisitor],

) -> list[Match]:

    """Run multiple visitors over the same AST and collect all matches.

    Args:
        tree: Parsed AST to analyze.
        visitors: List of PatternVisitor instances to run.

    Returns:
        Combined list of Match objects from all visitors.
    """

    all_matches: list[Match] = []

    for visitor in visitors:

        visitor.visit(tree)

        all_matches.extend(visitor.matches)

    return all_matches





def collect_python_files(path: str | Path) -> list[Path]:

    """Recursively collect all .py files under a path.

    Args:
        path: File or directory path.

    Returns:
        List of Path objects for Python files.
    """

    path = Path(path)

    if path.is_file():

        return [path] if path.suffix == ".py" else []

    return sorted(path.rglob("*.py"))





def discover_patterns(

    package_name: str,

    base_class: type,

) -> list[type]:

    """Auto-discover pattern classes in a package.

    Imports all modules in the given package and finds all subclasses
    of base_class defined in those modules.

    Args:
        package_name: Dotted package name (e.g. 'asta.visitors').
        base_class: The base class to search for subclasses of.

    Returns:
        List of discovered pattern classes.
    """

    package = importlib.import_module(package_name)

    patterns: list[type] = []



    if not hasattr(package, "__path__"):

        return patterns



    for _importer, module_name, _ispkg in pkgutil.iter_modules(package.__path__):

        full_name = f"{package_name}.{module_name}"

        try:

            module = importlib.import_module(full_name)

        except ImportError:

            continue



        for _name, obj in inspect.getmembers(module, inspect.isclass):

            if (

                issubclass(obj, base_class)

                and obj is not base_class

                and obj.__module__ == full_name

            ):

                patterns.append(obj)



    return patterns





def get_node_name(node: ast.AST) -> str:

    """Extract a human-readable name from an AST node.

    Handles Name, Attribute, Subscript, and Call nodes.
    """

    if isinstance(node, ast.Name):

        return node.id

    elif isinstance(node, ast.Attribute):

        value_name = get_node_name(node.value)

        return f"{value_name}.{node.attr}" if value_name else node.attr

    elif isinstance(node, ast.Call):

        return get_node_name(node.func)

    elif isinstance(node, ast.Subscript):

        return get_node_name(node.value)

    elif isinstance(node, ast.Constant):

        return repr(node.value)

    return ""

