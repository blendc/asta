"""remove_print — Remove all print() statements.

Strips `print(...)` calls from the code. Useful for cleaning
debug output before production deployment.

Example:
    Before:
        x = compute()
        print("DEBUG:", x)
        return x

    After:
        x = compute()
        return x
"""



from __future__ import annotations



import ast



from asta.core import PatternTransformer





class RemovePrint(PatternTransformer):

    """Remove all print() statement expressions."""



    name = "remove-print"

    description = "Removes all print() calls from the source."



    def visit_Expr(self, node: ast.Expr):

        if (

            isinstance(node.value, ast.Call)

            and isinstance(node.value.func, ast.Name)

            and node.value.func.id == "print"

        ):

            self.add_change(node, f"Removed print() call at line {node.lineno}")

            return None                   

        return self.generic_visit(node)

