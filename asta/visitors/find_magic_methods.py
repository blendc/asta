"""find_magic_methods — Detect dunder (magic) methods.

Finds:
- Lifecycle methods (`__init__`, `__del__`, `__new__`)
- Representation methods (`__repr__`, `__str__`, `__format__`)
- Comparison methods (`__eq__`, `__lt__`, `__hash__`)
- Container methods (`__len__`, `__getitem__`, `__iter__`)
- Context manager methods (`__enter__`, `__exit__`)
- Arithmetic methods (`__add__`, `__mul__`, etc.)
- Attribute access methods (`__getattr__`, `__setattr__`)

Categorizes each dunder method by its purpose.
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor



                               

DUNDER_CATEGORIES = {

               

    "__init__": "lifecycle",

    "__new__": "lifecycle",

    "__del__": "lifecycle",

    "__init_subclass__": "lifecycle",

    "__post_init__": "lifecycle",

                    

    "__repr__": "representation",

    "__str__": "representation",

    "__format__": "representation",

    "__bytes__": "representation",

    "__bool__": "representation",

                

    "__eq__": "comparison",

    "__ne__": "comparison",

    "__lt__": "comparison",

    "__le__": "comparison",

    "__gt__": "comparison",

    "__ge__": "comparison",

    "__hash__": "comparison",

               

    "__len__": "container",

    "__length_hint__": "container",

    "__getitem__": "container",

    "__setitem__": "container",

    "__delitem__": "container",

    "__contains__": "container",

    "__iter__": "container",

    "__next__": "container",

    "__reversed__": "container",

                     

    "__enter__": "context_manager",

    "__exit__": "context_manager",

    "__aenter__": "context_manager",

    "__aexit__": "context_manager",

                

    "__add__": "arithmetic",

    "__sub__": "arithmetic",

    "__mul__": "arithmetic",

    "__truediv__": "arithmetic",

    "__floordiv__": "arithmetic",

    "__mod__": "arithmetic",

    "__pow__": "arithmetic",

    "__radd__": "arithmetic",

    "__rsub__": "arithmetic",

    "__rmul__": "arithmetic",

    "__iadd__": "arithmetic",

    "__isub__": "arithmetic",

    "__imul__": "arithmetic",

    "__neg__": "arithmetic",

    "__pos__": "arithmetic",

    "__abs__": "arithmetic",

    "__int__": "arithmetic",

    "__float__": "arithmetic",

    "__complex__": "arithmetic",

    "__round__": "arithmetic",

                      

    "__getattr__": "attribute",

    "__getattribute__": "attribute",

    "__setattr__": "attribute",

    "__delattr__": "attribute",

    "__dir__": "attribute",

                

    "__get__": "descriptor",

    "__set__": "descriptor",

    "__delete__": "descriptor",

    "__set_name__": "descriptor",

              

    "__call__": "callable",

           

    "__class_getitem__": "class",

    "__subclasshook__": "class",

    "__instancecheck__": "class",

    "__subclasscheck__": "class",

           

    "__aiter__": "async",

    "__anext__": "async",

    "__await__": "async",

}





class FindMagicMethods(PatternVisitor):

    """Detect all dunder (magic) methods and categorize them."""



    name = "find-magic-methods"

    description = "Finds dunder methods and categorizes them by purpose."

    category = "visitor"



    def __init__(self, filename: str = "<unknown>", source_lines: list[str] | None = None):

        super().__init__(filename, source_lines)

        self._current_class: str | None = None



    def visit_ClassDef(self, node: ast.ClassDef):

        prev_class = self._current_class

        self._current_class = node.name

        self.generic_visit(node)

        self._current_class = prev_class



    def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef):

        if node.name.startswith("__") and node.name.endswith("__") and self._current_class:

            dunder_category = DUNDER_CATEGORIES.get(node.name, "other")

            qualified = f"{self._current_class}.{node.name}"



            self.add_match(

                node,

                name=qualified,

                message=f"{qualified} [{dunder_category}]",

                metadata={

                    "method": node.name,

                    "class": self._current_class,

                    "dunder_category": dunder_category,

                    "is_async": isinstance(node, ast.AsyncFunctionDef),

                },

            )

        self.generic_visit(node)



    def visit_FunctionDef(self, node: ast.FunctionDef):

        self._visit_function(node)



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        self._visit_function(node)

