"""import_graph — Build module-level import dependency graph.

Walks all Python files in a directory and builds a graph of
which modules import which other modules.
"""



from __future__ import annotations



import ast

from dataclasses import dataclass, field

from pathlib import Path



from asta.core import collect_python_files, parse_file





@dataclass

class ImportEdge:

    """A single import relationship."""



    source: str                    

    target: str                   

    names: list[str] = field(default_factory=list)                           

    is_relative: bool = False





@dataclass

class ImportGraph:

    """A graph of module import dependencies."""



    modules: set[str] = field(default_factory=set)

    edges: list[ImportEdge] = field(default_factory=list)



    def add_edge(self, source: str, target: str, names: list[str] | None = None, is_relative: bool = False):

        self.modules.add(source)

        self.modules.add(target)

        self.edges.append(ImportEdge(

            source=source,

            target=target,

            names=names or [],

            is_relative=is_relative,

        ))



    def get_imports(self, module: str) -> list[ImportEdge]:

        """Get all imports for a specific module."""

        return [e for e in self.edges if e.source == module]



    def get_importers(self, module: str) -> list[ImportEdge]:

        """Get all modules that import a specific module."""

        return [e for e in self.edges if e.target == module]





class ImportVisitor(ast.NodeVisitor):

    """Extract import statements from a module."""



    def __init__(self):

        self.imports: list[dict] = []



    def visit_Import(self, node: ast.Import):

        for alias in node.names:

            self.imports.append({

                "module": alias.name,

                "names": [alias.name],

                "is_relative": False,

            })

        self.generic_visit(node)



    def visit_ImportFrom(self, node: ast.ImportFrom):

        module = node.module or ""

        names = [alias.name for alias in (node.names or [])]

        is_relative = (node.level or 0) > 0



        self.imports.append({

            "module": module,

            "names": names,

            "is_relative": is_relative,

        })

        self.generic_visit(node)





def build_import_graph(path: str | Path) -> ImportGraph:

    """Build an import graph from a file or directory.

    Args:
        path: File or directory to analyze.

    Returns:
        ImportGraph with all discovered import relationships.
    """

    graph = ImportGraph()

    files = collect_python_files(path)

    root = Path(path) if Path(path).is_dir() else Path(path).parent



    for filepath in files:

        try:

            tree, _ = parse_file(filepath)

        except (SyntaxError, UnicodeDecodeError):

            continue



                                          

        try:

            relative = filepath.relative_to(root)

            parts = list(relative.parts)

            if parts[-1] == "__init__.py":

                parts = parts[:-1]

            else:

                parts[-1] = parts[-1].replace(".py", "")

            module_name = ".".join(parts)

        except ValueError:

            module_name = filepath.stem



        graph.modules.add(module_name)



        visitor = ImportVisitor()

        visitor.visit(tree)



        for imp in visitor.imports:

            graph.add_edge(

                source=module_name,

                target=imp["module"],

                names=imp["names"],

                is_relative=imp["is_relative"],

            )



    return graph

