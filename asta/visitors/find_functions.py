"""find_functions — Detect all function and method definitions.

Finds:
- Regular functions (`def foo():`)
- Async functions (`async def bar():`)
- Methods (functions inside a class body)
- Nested functions

Reports: name, arguments, return annotation, decorators, async status.
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindFunctions(PatternVisitor):

    """Detect all function definitions including methods and async functions."""



    name = "find-functions"

    description = "Finds all function and method definitions."

    category = "visitor"



    def __init__(self, filename: str = "<unknown>", source_lines: list[str] | None = None):

        super().__init__(filename, source_lines)

        self._class_stack: list[str] = []



    def visit_ClassDef(self, node: ast.ClassDef):

        self._class_stack.append(node.name)

        self.generic_visit(node)

        self._class_stack.pop()



    def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef):

        is_async = isinstance(node, ast.AsyncFunctionDef)

        is_method = len(self._class_stack) > 0

        class_name = self._class_stack[-1] if is_method else None

        qualified_name = f"{class_name}.{node.name}" if class_name else node.name



                               

        args = node.args

        arg_names = [arg.arg for arg in args.args]

        arg_count = len(arg_names)



                                 

        decorators = []

        for dec in node.decorator_list:

            if isinstance(dec, ast.Name):

                decorators.append(dec.id)

            elif isinstance(dec, ast.Attribute):

                decorators.append(ast.unparse(dec))

            elif isinstance(dec, ast.Call):

                decorators.append(ast.unparse(dec.func))



                           

        return_annotation = ast.unparse(node.returns) if node.returns else None



        kind = "async method" if is_async and is_method else (

            "method" if is_method else (

                "async function" if is_async else "function"

            )

        )



        self.add_match(

            node,

            name=qualified_name,

            message=f"{kind} {qualified_name}({', '.join(arg_names)})",

            metadata={

                "qualified_name": qualified_name,

                "args": arg_names,

                "arg_count": arg_count,

                "is_async": is_async,

                "is_method": is_method,

                "class_name": class_name,

                "decorators": decorators,

                "return_annotation": return_annotation,

                "has_docstring": (

                    isinstance(node.body[0], ast.Expr)

                    and isinstance(node.body[0].value, ast.Constant)

                    and isinstance(node.body[0].value.value, str)

                ) if node.body else False,

            },

        )



        self._class_stack.append(f"{qualified_name}.<local>")

        self.generic_visit(node)

        self._class_stack.pop()



    def visit_FunctionDef(self, node: ast.FunctionDef):

        self._visit_function(node)



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        self._visit_function(node)

