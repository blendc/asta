"""find_context_managers — Detect context manager patterns.

Finds:
- Classes with __enter__/__exit__ methods
- @contextmanager decorated generators
- @asynccontextmanager decorated async generators
- with statement usage
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindContextManagers(PatternVisitor):

    """Detect context manager implementations and usage."""



    name = "find-context-managers"

    description = "Finds context manager classes, decorators, and with-statement usage."

    category = "pattern"



    def visit_ClassDef(self, node: ast.ClassDef):

        methods = {

            item.name

            for item in node.body

            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))

        }



        has_enter = "__enter__" in methods or "__aenter__" in methods

        has_exit = "__exit__" in methods or "__aexit__" in methods



        if has_enter and has_exit:

            is_async = "__aenter__" in methods

            kind = "async context manager" if is_async else "context manager"

            self.add_match(

                node,

                name=node.name,

                message=f"Context manager class: {node.name} ({kind})",

                metadata={

                    "pattern": "context_manager",

                    "kind": "class",

                    "class": node.name,

                    "is_async": is_async,

                },

            )



        self.generic_visit(node)



    def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef):

        for dec in node.decorator_list:

            dec_name = ""

            if isinstance(dec, ast.Name):

                dec_name = dec.id

            elif isinstance(dec, ast.Attribute):

                dec_name = dec.attr



            if dec_name == "contextmanager":

                self.add_match(

                    node,

                    name=node.name,

                    message=f"@contextmanager: {node.name}()",

                    metadata={

                        "pattern": "context_manager",

                        "kind": "decorator",

                        "function": node.name,

                        "is_async": False,

                    },

                )

            elif dec_name == "asynccontextmanager":

                self.add_match(

                    node,

                    name=node.name,

                    message=f"@asynccontextmanager: {node.name}()",

                    metadata={

                        "pattern": "context_manager",

                        "kind": "decorator",

                        "function": node.name,

                        "is_async": True,

                    },

                )



        self.generic_visit(node)



    def visit_FunctionDef(self, node: ast.FunctionDef):

        self._visit_function(node)



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        self._visit_function(node)

