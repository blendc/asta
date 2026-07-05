"""size — Code size and structure metrics.

Calculates:
- Lines of code (LOC)
- Number of functions
- Number of classes
- Average arguments per function
- Deepest nesting level
- Async function percentage
- Decorator count
- Dataclass count
"""



from __future__ import annotations



import ast

from dataclasses import dataclass, field





@dataclass

class SizeMetrics:

    """Aggregate size metrics for a file or directory."""



    files: int = 0

    lines: int = 0

    blank_lines: int = 0

    comment_lines: int = 0

    code_lines: int = 0

    functions: int = 0

    async_functions: int = 0

    classes: int = 0

    methods: int = 0

    decorators: int = 0

    dataclasses: int = 0

    enums: int = 0

    total_args: int = 0

    max_function_lines: int = 0

    longest_function: str = ""

    deepest_nesting: int = 0

    imports: int = 0



    @property

    def avg_args(self) -> float:

        total_funcs = self.functions + self.methods

        return round(self.total_args / max(total_funcs, 1), 1)



    @property

    def async_pct(self) -> float:

        total_funcs = self.functions + self.methods

        return round(self.async_functions / max(total_funcs, 1) * 100, 1)



    def merge(self, other: SizeMetrics) -> SizeMetrics:

        """Merge another SizeMetrics into this one."""

        self.files += other.files

        self.lines += other.lines

        self.blank_lines += other.blank_lines

        self.comment_lines += other.comment_lines

        self.code_lines += other.code_lines

        self.functions += other.functions

        self.async_functions += other.async_functions

        self.classes += other.classes

        self.methods += other.methods

        self.decorators += other.decorators

        self.dataclasses += other.dataclasses

        self.enums += other.enums

        self.total_args += other.total_args

        self.imports += other.imports

        if other.max_function_lines > self.max_function_lines:

            self.max_function_lines = other.max_function_lines

            self.longest_function = other.longest_function

        if other.deepest_nesting > self.deepest_nesting:

            self.deepest_nesting = other.deepest_nesting

        return self





class SizeVisitor(ast.NodeVisitor):

    """Calculate size metrics for a single file."""



    def __init__(self, source_lines: list[str] | None = None):

        self.metrics = SizeMetrics(files=1)

        self._depth = 0

        self._class_stack: list[str] = []



        if source_lines:

            self.metrics.lines = len(source_lines)

            for line in source_lines:

                stripped = line.strip()

                if not stripped:

                    self.metrics.blank_lines += 1

                elif stripped.startswith("#"):

                    self.metrics.comment_lines += 1

                else:

                    self.metrics.code_lines += 1



    def visit_Import(self, node: ast.Import):

        self.metrics.imports += len(node.names)

        self.generic_visit(node)



    def visit_ImportFrom(self, node: ast.ImportFrom):

        self.metrics.imports += len(node.names) if node.names else 1

        self.generic_visit(node)



    def visit_ClassDef(self, node: ast.ClassDef):

        self.metrics.classes += 1

        self.metrics.decorators += len(node.decorator_list)



                             

        for dec in node.decorator_list:

            dec_name = ""

            if isinstance(dec, ast.Name):

                dec_name = dec.id

            elif isinstance(dec, ast.Call) and isinstance(dec.func, ast.Name):

                dec_name = dec.func.id

            if dec_name == "dataclass":

                self.metrics.dataclasses += 1



                        

        for base in node.bases:

            base_name = ""

            if isinstance(base, ast.Name):

                base_name = base.id

            elif isinstance(base, ast.Attribute):

                base_name = base.attr

            if base_name in ("Enum", "IntEnum", "StrEnum", "Flag", "IntFlag"):

                self.metrics.enums += 1



        self._class_stack.append(node.name)

        self.generic_visit(node)

        self._class_stack.pop()



    def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef):

        is_method = len(self._class_stack) > 0

        is_async = isinstance(node, ast.AsyncFunctionDef)



        if is_method:

            self.metrics.methods += 1

        else:

            self.metrics.functions += 1



        if is_async:

            self.metrics.async_functions += 1



        self.metrics.decorators += len(node.decorator_list)



                                       

        args = [a for a in node.args.args if a.arg not in ("self", "cls")]

        self.metrics.total_args += len(args)



                         

        if hasattr(node, "end_lineno") and node.end_lineno:

            func_lines = node.end_lineno - node.lineno + 1

            qualified = f"{self._class_stack[-1]}.{node.name}" if self._class_stack else node.name

            if func_lines > self.metrics.max_function_lines:

                self.metrics.max_function_lines = func_lines

                self.metrics.longest_function = qualified



        self.generic_visit(node)



    def visit_FunctionDef(self, node: ast.FunctionDef):

        self._visit_function(node)



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        self._visit_function(node)





def analyze_size(tree: ast.AST, source_lines: list[str] | None = None) -> SizeMetrics:

    """Analyze a single file's size metrics."""

    visitor = SizeVisitor(source_lines)

    visitor.visit(tree)

    return visitor.metrics

