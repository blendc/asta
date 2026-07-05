"""find_sql_injection — Detect SQL injection vulnerabilities.

Finds patterns where SQL queries are constructed using string
formatting (f-strings, .format(), %, +) instead of parameterized queries.

CWE-89: Improper Neutralization of Special Elements used in an SQL Command
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor, get_node_name





class FindSQLInjection(PatternVisitor):

    """Detect potential SQL injection via string-formatted queries."""



    name = "find-sql-injection"

    description = "Detects string-formatted SQL queries passed to execute()."

    category = "security"



    SQL_KEYWORDS = {"SELECT", "INSERT", "UPDATE", "DELETE", "DROP", "CREATE", "ALTER", "EXEC"}

    EXECUTE_METHODS = {"execute", "executemany", "executescript"}



    def _contains_sql(self, node: ast.AST) -> bool:

        """Check if a node contains SQL keywords in its string constants."""

        for child in ast.walk(node):

            if isinstance(child, ast.Constant) and isinstance(child.value, str):

                upper = child.value.upper().strip()

                if any(kw in upper for kw in self.SQL_KEYWORDS):

                    return True

        return False



    def _is_dynamic_string(self, node: ast.AST) -> bool:

        """Check if a node is a dynamically constructed string."""

                                   

        if isinstance(node, ast.JoinedStr):

            return any(isinstance(v, ast.FormattedValue) for v in node.values)

                      

        if isinstance(node, ast.Call):

            if (

                isinstance(node.func, ast.Attribute)

                and node.func.attr == "format"

            ):

                return True

                                     

        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):

            return True

                      

        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):

            if isinstance(node.left, ast.Constant) and isinstance(node.left.value, str):

                return True

        return False



    def visit_Call(self, node: ast.Call):

                                                           

        if isinstance(node.func, ast.Attribute) and node.func.attr in self.EXECUTE_METHODS:

            if node.args:

                arg = node.args[0]

                if self._is_dynamic_string(arg):

                    if self._contains_sql(arg) or isinstance(arg, (ast.BinOp, ast.JoinedStr)):

                        source = ast.unparse(arg)

                        if len(source) > 60:

                            source = source[:57] + "..."

                        self.add_match(

                            node,

                            name="sql_injection",

                            message=f"Potential SQL injection: dynamic string in {node.func.attr}()",

                            severity="error",

                            metadata={

                                "method": node.func.attr,

                                "query_source": source,

                                "cwe": "CWE-89",

                                "recommendation": "Use parameterized queries: execute('SELECT * FROM users WHERE id = ?', (user_id,))",

                            },

                        )



                                                                       

        self.generic_visit(node)



    def visit_Assign(self, node: ast.Assign):

        """Check for SQL strings assigned to variables using string formatting."""

        if self._is_dynamic_string(node.value) and self._contains_sql(node.value):

            source = ast.unparse(node.value)

            if len(source) > 60:

                source = source[:57] + "..."

            self.add_match(

                node,

                name="sql_string_formatting",

                message=f"SQL query built with string formatting: {source}",

                severity="warning",

                metadata={

                    "cwe": "CWE-89",

                    "recommendation": "Use parameterized queries instead of string formatting",

                },

            )

        self.generic_visit(node)

