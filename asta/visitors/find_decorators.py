"""find_decorators — Detect all decorator usage.

Finds:
- Simple decorators (`@staticmethod`)
- Parameterized decorators (`@app.route("/")`)
- Stacked decorators
- Decorator factories

Reports: decorator name, target function/class, and arguments.
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindDecorators(PatternVisitor):

    """Detect all decorated functions and classes."""



    name = "find-decorators"

    description = "Finds all decorator usage on functions and classes."

    category = "visitor"



    def _process_decorators(self, node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):

        target_type = "class" if isinstance(node, ast.ClassDef) else "function"



        for decorator in node.decorator_list:

            if isinstance(decorator, ast.Name):

                dec_name = decorator.id

                args = []

                is_call = False

            elif isinstance(decorator, ast.Attribute):

                dec_name = ast.unparse(decorator)

                args = []

                is_call = False

            elif isinstance(decorator, ast.Call):

                dec_name = ast.unparse(decorator.func)

                args = [ast.unparse(arg) for arg in decorator.args]

                is_call = True

            else:

                dec_name = ast.unparse(decorator)

                args = []

                is_call = False



            args_str = f"({', '.join(args)})" if is_call else ""

            self.add_match(

                decorator,

                name=dec_name,

                message=f"@{dec_name}{args_str} on {target_type} {node.name}",

                metadata={

                    "decorator": dec_name,

                    "target_name": node.name,

                    "target_type": target_type,

                    "arguments": args,

                    "is_call": is_call,

                },

            )



    def visit_FunctionDef(self, node: ast.FunctionDef):

        self._process_decorators(node)

        self.generic_visit(node)



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        self._process_decorators(node)

        self.generic_visit(node)



    def visit_ClassDef(self, node: ast.ClassDef):

        self._process_decorators(node)

        self.generic_visit(node)

