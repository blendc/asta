"""find_hardcoded_secrets — Detect hardcoded passwords, API keys, and tokens.

Finds variable assignments where the name suggests a secret and the
value is a string literal.

CWE-798: Use of Hard-coded Credentials
"""



from __future__ import annotations



import ast

import re



from asta.core import PatternVisitor





class FindHardcodedSecrets(PatternVisitor):

    """Detect hardcoded passwords, API keys, and tokens."""



    name = "find-hardcoded-secrets"

    description = "Detects hardcoded passwords, API keys, and tokens in assignments."

    category = "security"



                                                     

    SECRET_PATTERNS = [

        re.compile(r"(?i)(password|passwd|pwd)"),

        re.compile(r"(?i)(secret|token|api_key|apikey|api[-_]?key)"),

        re.compile(r"(?i)(auth[-_]?token|access[-_]?token|refresh[-_]?token)"),

        re.compile(r"(?i)(private[-_]?key|priv[-_]?key)"),

        re.compile(r"(?i)(database[-_]?url|db[-_]?url|connection[-_]?string)"),

        re.compile(r"(?i)(aws[-_]?secret|aws[-_]?key)"),

        re.compile(r"(?i)(encryption[-_]?key|signing[-_]?key)"),

    ]



                                                             

    MIN_SECRET_LENGTH = 4



    def _is_secret_name(self, name: str) -> bool:

        """Check if a variable name suggests it holds a secret."""

        return any(pattern.search(name) for pattern in self.SECRET_PATTERNS)



    def _is_hardcoded_string(self, node: ast.AST) -> tuple[bool, str]:

        """Check if a node is a hardcoded string value."""

        if isinstance(node, ast.Constant) and isinstance(node.value, str):

            if len(node.value) >= self.MIN_SECRET_LENGTH:

                return True, node.value

        return False, ""



    def visit_Assign(self, node: ast.Assign):

        for target in node.targets:

            if isinstance(target, ast.Name):

                if self._is_secret_name(target.id):

                    is_hardcoded, value = self._is_hardcoded_string(node.value)

                    if is_hardcoded:

                                                      

                        masked = value[:2] + "*" * (len(value) - 4) + value[-2:] if len(value) > 6 else "***"

                        self.add_match(

                            node,

                            name=target.id,

                            message=f"Hardcoded secret: {target.id} = \"{masked}\"",

                            severity="error",

                            metadata={

                                "variable": target.id,

                                "value_length": len(value),

                                "cwe": "CWE-798",

                                "recommendation": "Use environment variables or a secrets manager",

                            },

                        )

        self.generic_visit(node)



    def visit_AnnAssign(self, node: ast.AnnAssign):

        if isinstance(node.target, ast.Name) and node.value:

            if self._is_secret_name(node.target.id):

                is_hardcoded, value = self._is_hardcoded_string(node.value)

                if is_hardcoded:

                    masked = value[:2] + "*" * (len(value) - 4) + value[-2:] if len(value) > 6 else "***"

                    self.add_match(

                        node,

                        name=node.target.id,

                        message=f"Hardcoded secret: {node.target.id} = \"{masked}\"",

                        severity="error",

                        metadata={

                            "variable": node.target.id,

                            "value_length": len(value),

                            "cwe": "CWE-798",

                            "recommendation": "Use environment variables or a secrets manager",

                        },

                    )

        self.generic_visit(node)



    def visit_keyword(self, node: ast.keyword):

        """Check keyword arguments like connect(password="secret")."""

        if node.arg and self._is_secret_name(node.arg):

            is_hardcoded, value = self._is_hardcoded_string(node.value)

            if is_hardcoded:

                masked = value[:2] + "*" * (len(value) - 4) + value[-2:] if len(value) > 6 else "***"

                self.add_match(

                    node,

                    name=node.arg,

                    message=f"Hardcoded secret in keyword argument: {node.arg}=\"{masked}\"",

                    severity="error",

                    metadata={

                        "argument": node.arg,

                        "value_length": len(value),

                        "cwe": "CWE-798",

                        "recommendation": "Use environment variables or a secrets manager",

                    },

                )

        self.generic_visit(node)

