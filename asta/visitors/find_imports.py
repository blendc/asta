"""find_imports — Detect all import statements.

Finds:
- `import X`
- `from X import Y`
- Relative imports (`from . import Z`)
- Aliased imports (`import X as Y`)

Example output:
    line 1: import os (module: os)
    line 3: from pathlib import Path (module: pathlib, name: Path)
    line 5: from . import utils (relative import, level=1)
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindImports(PatternVisitor):

    """Detect all import and from-import statements."""



    name = "find-imports"

    description = "Finds all import and from-import statements."

    category = "visitor"



    def visit_Import(self, node: ast.Import):

        for alias in node.names:

            alias_info = f" as {alias.asname}" if alias.asname else ""

            self.add_match(

                node,

                name=alias.name,

                message=f"import {alias.name}{alias_info}",

                metadata={

                    "module": alias.name,

                    "alias": alias.asname,

                    "is_from": False,

                    "level": 0,

                },

            )

        self.generic_visit(node)



    def visit_ImportFrom(self, node: ast.ImportFrom):

        module = node.module or ""

        level = node.level or 0

        prefix = "." * level



        for alias in (node.names or []):

            alias_info = f" as {alias.asname}" if alias.asname else ""

            self.add_match(

                node,

                name=alias.name,

                message=f"from {prefix}{module} import {alias.name}{alias_info}",

                metadata={

                    "module": module,

                    "imported_name": alias.name,

                    "alias": alias.asname,

                    "is_from": True,

                    "level": level,

                    "is_relative": level > 0,

                },

            )

        self.generic_visit(node)

