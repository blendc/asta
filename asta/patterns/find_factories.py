"""find_factories — Detect factory patterns.

Detects:
1. Factory functions — functions that return instances of different classes
2. Factory methods — classmethods/staticmethods that create instances
3. Abstract factory classes — classes with create_* methods
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindFactories(PatternVisitor):

    """Detect factory pattern implementations."""



    name = "find-factories"

    description = "Detects factory functions, factory methods, and abstract factories."

    category = "pattern"



    FACTORY_PREFIXES = ("create_", "make_", "build_", "new_", "get_or_create_")

    FACTORY_NAMES = ("factory", "create", "make", "build", "from_dict", "from_json", "from_config")



    def __init__(self, filename: str = "<unknown>", source_lines: list[str] | None = None):

        super().__init__(filename, source_lines)

        self._current_class: str | None = None



    def visit_ClassDef(self, node: ast.ClassDef):

                                                                               

        factory_methods = []

        for item in node.body:

            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):

                if any(item.name.startswith(p) for p in self.FACTORY_PREFIXES):

                    factory_methods.append(item.name)



        if len(factory_methods) >= 2:

            self.add_match(

                node,

                name=node.name,

                message=f"Factory class: {node.name} ({', '.join(factory_methods)})",

                metadata={

                    "pattern": "factory",

                    "kind": "abstract_factory",

                    "class": node.name,

                    "factory_methods": factory_methods,

                },

            )



        prev_class = self._current_class

        self._current_class = node.name

        self.generic_visit(node)

        self._current_class = prev_class



    def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef):

        is_factory_name = (

            any(node.name.startswith(p) for p in self.FACTORY_PREFIXES)

            or node.name in self.FACTORY_NAMES

        )



                                                  

        is_classmethod = any(

            isinstance(d, ast.Name) and d.id in ("classmethod", "staticmethod")

            for d in node.decorator_list

        )



        if is_factory_name:

            if self._current_class and is_classmethod:

                self.add_match(

                    node,

                    name=f"{self._current_class}.{node.name}",

                    message=f"Factory method: {self._current_class}.{node.name}()",

                    metadata={

                        "pattern": "factory",

                        "kind": "factory_method",

                        "class": self._current_class,

                        "method": node.name,

                    },

                )

            elif not self._current_class:

                self.add_match(

                    node,

                    name=node.name,

                    message=f"Factory function: {node.name}()",

                    metadata={

                        "pattern": "factory",

                        "kind": "factory_function",

                        "function": node.name,

                    },

                )



        self.generic_visit(node)



    def visit_FunctionDef(self, node: ast.FunctionDef):

        self._visit_function(node)



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        self._visit_function(node)

