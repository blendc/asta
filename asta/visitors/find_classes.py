"""find_classes — Detect all class definitions.

Finds:
- Regular classes
- Dataclasses
- Abstract classes
- Classes with decorators
- Nested classes

Reports: name, base classes, decorators, method count, metaclass.
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindClasses(PatternVisitor):

    """Detect all class definitions with inheritance and decorator info."""



    name = "find-classes"

    description = "Finds all class definitions."

    category = "visitor"



    def visit_ClassDef(self, node: ast.ClassDef):

                              

        bases = [ast.unparse(base) for base in node.bases]



                                 

        decorators = []

        for dec in node.decorator_list:

            if isinstance(dec, ast.Name):

                decorators.append(dec.id)

            elif isinstance(dec, ast.Attribute):

                decorators.append(ast.unparse(dec))

            elif isinstance(dec, ast.Call):

                decorators.append(ast.unparse(dec.func))



                                           

        methods = []

        class_vars = []

        for item in node.body:

            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):

                methods.append(item.name)

            elif isinstance(item, (ast.Assign, ast.AnnAssign)):

                if isinstance(item, ast.AnnAssign) and item.target:

                    if isinstance(item.target, ast.Name):

                        class_vars.append(item.target.id)

                elif isinstance(item, ast.Assign):

                    for target in item.targets:

                        if isinstance(target, ast.Name):

                            class_vars.append(target.id)



                                         

        metaclass = None

        for keyword in node.keywords:

            if keyword.arg == "metaclass":

                metaclass = ast.unparse(keyword.value)



                              

        is_dataclass = "dataclass" in decorators

        is_abstract = any(

            b in ("ABC", "ABCMeta") or b.endswith(".ABC") or b.endswith(".ABCMeta")

            for b in bases

        )



        has_docstring = (

            bool(node.body)

            and isinstance(node.body[0], ast.Expr)

            and isinstance(node.body[0].value, ast.Constant)

            and isinstance(node.body[0].value.value, str)

        )



        bases_str = f"({', '.join(bases)})" if bases else ""

        self.add_match(

            node,

            name=node.name,

            message=f"class {node.name}{bases_str} — {len(methods)} methods, {len(class_vars)} class vars",

            metadata={

                "bases": bases,

                "decorators": decorators,

                "methods": methods,

                "method_count": len(methods),

                "class_vars": class_vars,

                "metaclass": metaclass,

                "is_dataclass": is_dataclass,

                "is_abstract": is_abstract,

                "has_docstring": has_docstring,

            },

        )

        self.generic_visit(node)

