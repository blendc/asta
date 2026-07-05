"""find_docstrings — Detect docstrings and missing docstrings.

Finds:
- Module-level docstrings
- Class docstrings
- Function/method docstrings
- Functions and classes *missing* docstrings

Useful for documentation coverage analysis.
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindDocstrings(PatternVisitor):

    """Detect docstrings and report missing ones."""



    name = "find-docstrings"

    description = "Finds all docstrings and reports functions/classes missing them."

    category = "visitor"



    def _get_docstring(self, node: ast.AST) -> str | None:

        """Extract docstring from a node if present."""

        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):

            if (

                node.body

                and isinstance(node.body[0], ast.Expr)

                and isinstance(node.body[0].value, ast.Constant)

                and isinstance(node.body[0].value.value, str)

            ):

                return node.body[0].value.value

        return None



    def visit_Module(self, node: ast.Module):

        docstring = self._get_docstring(node)

        if docstring:

            self.add_match(

                node.body[0],

                name="<module>",

                message=f"Module docstring: {docstring[:80].strip()}...",

                metadata={"type": "module", "docstring": docstring, "has_docstring": True},

            )

        self.generic_visit(node)



    def visit_ClassDef(self, node: ast.ClassDef):

        docstring = self._get_docstring(node)

        if docstring:

            self.add_match(

                node,

                name=node.name,

                message=f"Class docstring: {docstring[:80].strip()}",

                metadata={"type": "class", "docstring": docstring, "has_docstring": True},

            )

        else:

            self.add_match(

                node,

                name=node.name,

                message=f"Class {node.name} is missing a docstring",

                severity="warning",

                metadata={"type": "class", "has_docstring": False},

            )

        self.generic_visit(node)



    def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef):

        docstring = self._get_docstring(node)

        if docstring:

            self.add_match(

                node,

                name=node.name,

                message=f"Function docstring: {docstring[:80].strip()}",

                metadata={"type": "function", "docstring": docstring, "has_docstring": True},

            )

        else:

                                                                

            if not node.name.startswith("_"):

                self.add_match(

                    node,

                    name=node.name,

                    message=f"Function {node.name}() is missing a docstring",

                    severity="warning",

                    metadata={"type": "function", "has_docstring": False},

                )

        self.generic_visit(node)



    def visit_FunctionDef(self, node: ast.FunctionDef):

        self._visit_function(node)



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        self._visit_function(node)

