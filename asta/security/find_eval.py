"""find_eval — Detect dangerous eval() and exec() calls.

eval() and exec() can execute arbitrary code, making them a common
attack vector when used with user-supplied input.

CWE-95: Improper Neutralization of Directives in Dynamically Evaluated Code
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindEval(PatternVisitor):

    """Detect eval() and exec() calls."""



    name = "find-eval"

    description = "Detects eval() and exec() calls which can execute arbitrary code."

    category = "security"



    DANGEROUS_FUNCTIONS = {"eval", "exec", "compile"}



    def visit_Call(self, node: ast.Call):

        if isinstance(node.func, ast.Name) and node.func.id in self.DANGEROUS_FUNCTIONS:

                                                                               

            is_literal = (

                len(node.args) >= 1

                and isinstance(node.args[0], ast.Constant)

                and isinstance(node.args[0].value, str)

            )



            severity = "warning" if is_literal else "error"

            note = " (literal string — lower risk)" if is_literal else " (potentially dynamic input)"



            self.add_match(

                node,

                name=node.func.id,

                message=f"Dangerous {node.func.id}() call{note}",

                severity=severity,

                metadata={

                    "function": node.func.id,

                    "is_literal": is_literal,

                    "cwe": "CWE-95",

                },

            )

        self.generic_visit(node)

