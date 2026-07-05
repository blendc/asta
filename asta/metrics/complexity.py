"""complexity — Cyclomatic complexity calculator.

Calculates the cyclomatic complexity of each function in a Python file.
Complexity is incremented by:
- Each `if`, `elif`, `while`, `for` statement
- Each `and`, `or` in boolean expressions
- Each `except` clause
- Each conditional expression (ternary)
- Each `assert` statement
- Each comprehension `if` clause

A complexity of 1-5 is considered simple, 6-10 moderate, 11+ complex.
"""



from __future__ import annotations



import ast

from dataclasses import dataclass



from asta.core import PatternVisitor





@dataclass

class ComplexityResult:

    """Complexity measurement for a single function."""



    name: str

    qualified_name: str

    line: int

    complexity: int

    grade: str                 



    @staticmethod

    def get_grade(complexity: int) -> str:

        if complexity <= 5:

            return "A"

        elif complexity <= 10:

            return "B"

        elif complexity <= 20:

            return "C"

        elif complexity <= 30:

            return "D"

        else:

            return "F"





class ComplexityVisitor(ast.NodeVisitor):

    """Calculate cyclomatic complexity for a single function."""



    def __init__(self):

        self.complexity = 1                   



    def visit_If(self, node: ast.If):

        self.complexity += 1

        self.generic_visit(node)



    def visit_While(self, node: ast.While):

        self.complexity += 1

        self.generic_visit(node)



    def visit_For(self, node: ast.For):

        self.complexity += 1

        self.generic_visit(node)



    def visit_AsyncFor(self, node: ast.AsyncFor):

        self.complexity += 1

        self.generic_visit(node)



    def visit_ExceptHandler(self, node: ast.ExceptHandler):

        self.complexity += 1

        self.generic_visit(node)



    def visit_Assert(self, node: ast.Assert):

        self.complexity += 1

        self.generic_visit(node)



    def visit_BoolOp(self, node: ast.BoolOp):

                                               

        self.complexity += len(node.values) - 1

        self.generic_visit(node)



    def visit_IfExp(self, node: ast.IfExp):

        self.complexity += 1

        self.generic_visit(node)



    def visit_comprehension(self, node: ast.comprehension):

                                                      

        self.complexity += len(node.ifs)

        self.generic_visit(node)





class FindComplexity(PatternVisitor):

    """Calculate cyclomatic complexity for all functions in a file."""



    name = "find-complexity"

    description = "Calculates cyclomatic complexity for each function."

    category = "metrics"



    def __init__(self, filename: str = "<unknown>", source_lines: list[str] | None = None):

        super().__init__(filename, source_lines)

        self.results: list[ComplexityResult] = []

        self._class_stack: list[str] = []



    def visit_ClassDef(self, node: ast.ClassDef):

        self._class_stack.append(node.name)

        self.generic_visit(node)

        self._class_stack.pop()



    def _analyze_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef):

        class_name = self._class_stack[-1] if self._class_stack else None

        qualified_name = f"{class_name}.{node.name}" if class_name else node.name



        visitor = ComplexityVisitor()

        visitor.visit(node)

        complexity = visitor.complexity

        grade = ComplexityResult.get_grade(complexity)



        result = ComplexityResult(

            name=node.name,

            qualified_name=qualified_name,

            line=node.lineno,

            complexity=complexity,

            grade=grade,

        )

        self.results.append(result)



        severity = "info" if grade in ("A", "B") else "warning" if grade == "C" else "error"



        self.add_match(

            node,

            name=qualified_name,

            message=f"{qualified_name} — complexity {complexity} (grade {grade})",

            severity=severity,

            metadata={

                "complexity": complexity,

                "grade": grade,

            },

        )



        self.generic_visit(node)



    def visit_FunctionDef(self, node: ast.FunctionDef):

        self._analyze_function(node)



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        self._analyze_function(node)

