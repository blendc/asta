"""find_shell_injection — Detect command injection vulnerabilities.

Finds:
- os.system() calls
- os.popen() calls
- subprocess.call/run/Popen with shell=True
- commands.getoutput() (legacy)

CWE-78: Improper Neutralization of Special Elements used in an OS Command
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor, get_node_name





class FindShellInjection(PatternVisitor):

    """Detect OS command injection vulnerabilities."""



    name = "find-shell-injection"

    description = "Detects os.system(), subprocess(shell=True), and similar patterns."

    category = "security"



                                                  

    ALWAYS_DANGEROUS = {

        "os.system",

        "os.popen",

        "os.popen2",

        "os.popen3",

        "os.popen4",

        "commands.getoutput",

        "commands.getstatusoutput",

    }



                                         

    SHELL_FUNCTIONS = {

        "subprocess.call",

        "subprocess.check_call",

        "subprocess.check_output",

        "subprocess.run",

        "subprocess.Popen",

    }



    def visit_Call(self, node: ast.Call):

        func_name = get_node_name(node.func)



                                          

        if func_name in self.ALWAYS_DANGEROUS:

            self.add_match(

                node,

                name=func_name,

                message=f"{func_name}() — executes shell commands, vulnerable to injection",

                severity="error",

                metadata={

                    "function": func_name,

                    "cwe": "CWE-78",

                    "recommendation": "Use subprocess.run() with a list of arguments instead",

                },

            )



                                                    

        elif func_name in self.SHELL_FUNCTIONS:

            has_shell_true = any(

                kw.arg == "shell"

                and isinstance(kw.value, ast.Constant)

                and kw.value.value is True

                for kw in node.keywords

            )

            if has_shell_true:

                self.add_match(

                    node,

                    name=func_name,

                    message=f"{func_name}(shell=True) — shell injection risk",

                    severity="error",

                    metadata={

                        "function": func_name,

                        "shell": True,

                        "cwe": "CWE-78",

                        "recommendation": "Remove shell=True and pass arguments as a list",

                    },

                )



        self.generic_visit(node)

