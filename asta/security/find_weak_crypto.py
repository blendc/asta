"""find_weak_crypto — Detect weak cryptographic algorithms.

Finds usage of deprecated or weak hashing algorithms like MD5 and SHA1,
and warns about their use for security-sensitive purposes.

CWE-328: Use of Weak Hash
CWE-327: Use of a Broken or Risky Cryptographic Algorithm
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor, get_node_name





class FindWeakCrypto(PatternVisitor):

    """Detect usage of weak cryptographic algorithms."""



    name = "find-weak-crypto"

    description = "Detects MD5, SHA1, DES, and other weak crypto usage."

    category = "security"



    WEAK_HASH_FUNCTIONS = {

        "hashlib.md5": ("MD5", "CWE-328"),

        "hashlib.sha1": ("SHA1", "CWE-328"),

        "hashlib.new": None,                             

    }



    WEAK_HASH_NAMES = {"md5", "sha1", "md4", "md2"}



    WEAK_ALGORITHMS = {

        "DES": "CWE-327",

        "RC4": "CWE-327",

        "RC2": "CWE-327",

        "Blowfish": "CWE-327",

    }



    def visit_Call(self, node: ast.Call):

        func_name = get_node_name(node.func)



                                         

        if func_name in self.WEAK_HASH_FUNCTIONS:

            info = self.WEAK_HASH_FUNCTIONS[func_name]



            if info is not None:

                algo, cwe = info

                self.add_match(

                    node,

                    name=func_name,

                    message=f"Weak hash algorithm: {algo} — not suitable for security purposes",

                    severity="warning",

                    metadata={

                        "function": func_name,

                        "algorithm": algo,

                        "cwe": cwe,

                        "recommendation": f"Use hashlib.sha256() or hashlib.sha3_256() instead of {algo}",

                    },

                )

            elif func_name == "hashlib.new":

                                                              

                if node.args and isinstance(node.args[0], ast.Constant):

                    algo_name = str(node.args[0].value).lower()

                    if algo_name in self.WEAK_HASH_NAMES:

                        self.add_match(

                            node,

                            name=func_name,

                            message=f"Weak hash algorithm: hashlib.new('{algo_name}')",

                            severity="warning",

                            metadata={

                                "function": func_name,

                                "algorithm": algo_name,

                                "cwe": "CWE-328",

                                "recommendation": f"Use a stronger algorithm like sha256 or sha3_256",

                            },

                        )



        self.generic_visit(node)



    def visit_ImportFrom(self, node: ast.ImportFrom):

        """Check for imports from weak crypto modules."""

        if node.module and "Crypto" in node.module:

            for alias in (node.names or []):

                if alias.name in self.WEAK_ALGORITHMS:

                    cwe = self.WEAK_ALGORITHMS[alias.name]

                    self.add_match(

                        node,

                        name=alias.name,

                        message=f"Weak cipher import: {alias.name} from {node.module}",

                        severity="warning",

                        metadata={

                            "module": node.module,

                            "algorithm": alias.name,

                            "cwe": cwe,

                            "recommendation": f"Use AES or ChaCha20 instead of {alias.name}",

                        },

                    )

        self.generic_visit(node)

