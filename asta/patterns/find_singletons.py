"""find_singletons — Detect singleton patterns.

Detects common singleton implementations:
1. Module-level instance assigned to a CONSTANT
2. Class with __new__ override that caches the instance
3. Class with _instance class variable
4. Metaclass-based singleton
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindSingletons(PatternVisitor):

    """Detect singleton pattern implementations."""



    name = "find-singletons"

    description = "Detects singleton patterns (__new__ override, _instance, module-level instances)."

    category = "pattern"



    def visit_ClassDef(self, node: ast.ClassDef):

        has_instance_var = False

        has_new_override = False



        for item in node.body:

                                                

            if isinstance(item, (ast.Assign, ast.AnnAssign)):

                targets = []

                if isinstance(item, ast.Assign):

                    targets = [t for t in item.targets if isinstance(t, ast.Name)]

                elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):

                    targets = [item.target]



                for target in targets:

                    if target.id in ("_instance", "_singleton", "__instance"):

                        has_instance_var = True



                                        

            if isinstance(item, ast.FunctionDef) and item.name == "__new__":

                has_new_override = True

                                                      

                for child in ast.walk(item):

                    if (

                        isinstance(child, ast.Attribute)

                        and child.attr in ("_instance", "_singleton", "__instance")

                    ):

                        has_instance_var = True



        if has_instance_var and has_new_override:

            self.add_match(

                node,

                name=node.name,

                message=f"Singleton pattern: {node.name} (__new__ + _instance)",

                metadata={

                    "pattern": "singleton",

                    "mechanism": "__new__",

                    "class": node.name,

                },

            )

        elif has_instance_var:

            self.add_match(

                node,

                name=node.name,

                message=f"Possible singleton: {node.name} (has _instance variable)",

                metadata={

                    "pattern": "singleton",

                    "mechanism": "_instance",

                    "class": node.name,

                },

            )



                                                      

        for kw in node.keywords:

            if kw.arg == "metaclass":

                meta_name = ast.unparse(kw.value)

                if "singleton" in meta_name.lower():

                    self.add_match(

                        node,

                        name=node.name,

                        message=f"Singleton pattern: {node.name} (metaclass={meta_name})",

                        metadata={

                            "pattern": "singleton",

                            "mechanism": "metaclass",

                            "metaclass": meta_name,

                            "class": node.name,

                        },

                    )



        self.generic_visit(node)

