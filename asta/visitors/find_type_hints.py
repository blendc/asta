"""find_type_hints — Detect type annotations.

Finds:
- Function argument annotations
- Function return type annotations
- Variable annotations (`x: int = 5`)
- Functions missing type hints

Useful for type coverage analysis.
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindTypeHints(PatternVisitor):

    """Detect type annotations and report missing ones."""



    name = "find-type-hints"

    description = "Finds type annotations and reports functions missing them."

    category = "visitor"



    def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef):

        args = node.args



                                                 

        annotated_args = []

        unannotated_args = []



        for arg in args.args:

            if arg.arg == "self" or arg.arg == "cls":

                continue

            if arg.annotation:

                annotated_args.append({

                    "name": arg.arg,

                    "annotation": ast.unparse(arg.annotation),

                })

            else:

                unannotated_args.append(arg.arg)



                                 

        has_return = node.returns is not None

        return_annotation = ast.unparse(node.returns) if node.returns else None



        total_args = len(annotated_args) + len(unannotated_args)

        if total_args > 0 or has_return:

            coverage = len(annotated_args) / max(total_args, 1) * 100



            self.add_match(

                node,

                name=node.name,

                message=(

                    f"def {node.name}() — "

                    f"{len(annotated_args)}/{total_args} args annotated"

                    f"{', return: ' + return_annotation if return_annotation else ', no return type'}"

                ),

                severity="info" if coverage == 100 and has_return else "warning",

                metadata={

                    "annotated_args": annotated_args,

                    "unannotated_args": unannotated_args,

                    "return_annotation": return_annotation,

                    "has_return_type": has_return,

                    "coverage_pct": round(coverage, 1),

                },

            )



        self.generic_visit(node)



    def visit_FunctionDef(self, node: ast.FunctionDef):

        self._visit_function(node)



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        self._visit_function(node)



    def visit_AnnAssign(self, node: ast.AnnAssign):

        if isinstance(node.target, ast.Name):

            annotation = ast.unparse(node.annotation)

            value = ast.unparse(node.value) if node.value else None

            msg = f"{node.target.id}: {annotation}"

            if value:

                msg += f" = {value[:40]}"



            self.add_match(

                node,

                name=node.target.id,

                message=msg,

                metadata={

                    "variable": node.target.id,

                    "annotation": annotation,

                    "value": value,

                    "kind": "variable_annotation",

                },

            )

        self.generic_visit(node)

