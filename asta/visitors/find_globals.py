"""find_globals — Detect module-level variables and global statements.

Finds:
- Module-level variable assignments (`x = 10`)
- Module-level constant patterns (`MAX_SIZE = 1024`)
- `global` keyword usage inside functions
- Module-level annotated assignments (`x: int = 5`)
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindGlobals(PatternVisitor):

    """Detect module-level variable assignments and global statements."""



    name = "find-globals"

    description = "Finds module-level variables and global keyword usage."

    category = "visitor"



    def __init__(self, filename: str = "<unknown>", source_lines: list[str] | None = None):

        super().__init__(filename, source_lines)

        self._scope_depth = 0



    def visit_FunctionDef(self, node: ast.FunctionDef):

        self._scope_depth += 1

        self.generic_visit(node)

        self._scope_depth -= 1



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        self._scope_depth += 1

        self.generic_visit(node)

        self._scope_depth -= 1



    def visit_ClassDef(self, node: ast.ClassDef):

        self._scope_depth += 1

        self.generic_visit(node)

        self._scope_depth -= 1



    def visit_Assign(self, node: ast.Assign):

        if self._scope_depth == 0:

            for target in node.targets:

                names = self._extract_names(target)

                for name in names:

                    is_constant = name.isupper() or name.upper() == name

                    value_repr = ast.unparse(node.value)

                    if len(value_repr) > 60:

                        value_repr = value_repr[:57] + "..."



                    self.add_match(

                        node,

                        name=name,

                        message=f"{'Constant' if is_constant else 'Global'}: {name} = {value_repr}",

                        metadata={

                            "is_constant": is_constant,

                            "value": value_repr,

                            "kind": "assignment",

                        },

                    )

        self.generic_visit(node)



    def visit_AnnAssign(self, node: ast.AnnAssign):

        if self._scope_depth == 0 and node.target:

            names = self._extract_names(node.target)

            annotation = ast.unparse(node.annotation)

            value_repr = ast.unparse(node.value) if node.value else None



            for name in names:

                msg = f"Annotated global: {name}: {annotation}"

                if value_repr:

                    msg += f" = {value_repr[:40]}"



                self.add_match(

                    node,

                    name=name,

                    message=msg,

                    metadata={

                        "annotation": annotation,

                        "value": value_repr,

                        "kind": "annotated_assignment",

                    },

                )

        self.generic_visit(node)



    def visit_Global(self, node: ast.Global):

        for name in node.names:

            self.add_match(

                node,

                name=name,

                message=f"global {name} (inside a function)",

                severity="warning",

                metadata={"kind": "global_statement"},

            )

        self.generic_visit(node)



    def _extract_names(self, target: ast.AST) -> list[str]:

        """Extract variable names from an assignment target."""

        if isinstance(target, ast.Name):

            return [target.id]

        elif isinstance(target, ast.Tuple):

            names = []

            for elt in target.elts:

                names.extend(self._extract_names(elt))

            return names

        return []

