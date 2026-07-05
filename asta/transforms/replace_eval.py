"""replace_eval — Replace eval() with ast.literal_eval().

Replaces `eval(expr)` with `ast.literal_eval(expr)` where the
expression is a simple literal. This is a common security fix.

Example:
    Before: data = eval(user_input)
    After:  data = ast.literal_eval(user_input)

Note: This is a conservative transform — it replaces all eval()
calls. Manual review is recommended to ensure the replacement is safe.
"""



from __future__ import annotations



import ast



from asta.core import PatternTransformer





class ReplaceEval(PatternTransformer):

    """Replace eval() calls with ast.literal_eval()."""



    name = "replace-eval"

    description = "Replaces eval() with ast.literal_eval() for safety."



    def __init__(self):

        super().__init__()

        self._needs_import = False



    def visit_Call(self, node: ast.Call):

        if isinstance(node.func, ast.Name) and node.func.id == "eval":

            self.add_change(node, "Replaced eval() with ast.literal_eval()")

            self._needs_import = True

                                                

            node.func = ast.Attribute(

                value=ast.Name(id="ast", ctx=ast.Load()),

                attr="literal_eval",

                ctx=ast.Load(),

            )

        return self.generic_visit(node)



    def visit_Module(self, node: ast.Module):

                                       

        node = self.generic_visit(node)



                                         

        if self._needs_import:

            has_ast_import = any(

                isinstance(stmt, ast.Import)

                and any(alias.name == "ast" for alias in stmt.names)

                for stmt in node.body

            )

            if not has_ast_import:

                import_stmt = ast.Import(names=[ast.alias(name="ast")])

                                                               

                insert_idx = 0

                for i, stmt in enumerate(node.body):

                    if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):

                        insert_idx = i + 1

                    elif isinstance(stmt, ast.ImportFrom) and stmt.module == "__future__":

                        insert_idx = i + 1

                    else:

                        break

                node.body.insert(insert_idx, import_stmt)



        return node

