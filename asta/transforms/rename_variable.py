"""rename_variable — Rename all occurrences of a variable.

Transforms all Name nodes matching `old_name` to `new_name` within
the same scope. Handles assignments, references, and annotations.

Example:
    Before: x = 10; print(x)
    After:  count = 10; print(count)
"""



from __future__ import annotations



import ast



from asta.core import PatternTransformer





class RenameVariable(PatternTransformer):

    """Rename all occurrences of a variable."""



    name = "rename-variable"

    description = "Renames all occurrences of a variable in the source."



    def __init__(self, old_name: str, new_name: str):

        super().__init__()

        self.old_name = old_name

        self.new_name = new_name



    def visit_Name(self, node: ast.Name):

        if node.id == self.old_name:

            self.add_change(node, f"Renamed variable '{self.old_name}' → '{self.new_name}'")

            node.id = self.new_name

        return self.generic_visit(node)



    def visit_arg(self, node: ast.arg):

        if node.arg == self.old_name:

            self.add_change(node, f"Renamed argument '{self.old_name}' → '{self.new_name}'")

            node.arg = self.new_name

        return self.generic_visit(node)



    def visit_Global(self, node: ast.Global):

        node.names = [

            self.new_name if n == self.old_name else n

            for n in node.names

        ]

        return self.generic_visit(node)



    def visit_Nonlocal(self, node: ast.Nonlocal):

        node.names = [

            self.new_name if n == self.old_name else n

            for n in node.names

        ]

        return self.generic_visit(node)

