"""find_exec — Detect exec() and dynamic code execution.

Separate from find_eval for finer-grained control. This specifically
targets exec() with its multi-statement execution capability.

CWE-95: Improper Neutralization of Directives in Dynamically Evaluated Code
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindExec(PatternVisitor):

    """Detect exec() calls and __import__() usage."""



    name = "find-exec"

    description = "Detects exec() and __import__() calls."

    category = "security"



    def visit_Call(self, node: ast.Call):

        if isinstance(node.func, ast.Name):

            if node.func.id == "exec":

                self.add_match(

                    node,

                    name="exec",

                    message="exec() call — can execute arbitrary multi-line code",

                    severity="error",

                    metadata={"function": "exec", "cwe": "CWE-95"},

                )

            elif node.func.id == "__import__":

                self.add_match(

                    node,

                    name="__import__",

                    message="__import__() call — dynamic import, potential code injection",

                    severity="warning",

                    metadata={"function": "__import__", "cwe": "CWE-95"},

                )

        self.generic_visit(node)

