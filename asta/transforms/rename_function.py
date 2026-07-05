"""rename_function — Rename a function and all its call sites.

Transforms both the function definition and all Call nodes that
reference the old name.

Example:
    Before: def get_data(): ...  result = get_data()
    After:  def fetch_data(): ...  result = fetch_data()
"""



from __future__ import annotations



import ast



from asta.core import PatternTransformer





class RenameFunction(PatternTransformer):

    """Rename a function definition and all its call sites."""



    name = "rename-function"

    description = "Renames a function and updates all call sites."



    def __init__(self, old_name: str, new_name: str):

        super().__init__()

        self.old_name = old_name

        self.new_name = new_name



    def visit_FunctionDef(self, node: ast.FunctionDef):

        if node.name == self.old_name:

            self.add_change(node, f"Renamed function '{self.old_name}' → '{self.new_name}'")

            node.name = self.new_name

        return self.generic_visit(node)



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        if node.name == self.old_name:

            self.add_change(node, f"Renamed async function '{self.old_name}' → '{self.new_name}'")

            node.name = self.new_name

        return self.generic_visit(node)



    def visit_Call(self, node: ast.Call):

        if isinstance(node.func, ast.Name) and node.func.id == self.old_name:

            self.add_change(node, f"Updated call site: {self.old_name}() → {self.new_name}()")

            node.func.id = self.new_name

        return self.generic_visit(node)

