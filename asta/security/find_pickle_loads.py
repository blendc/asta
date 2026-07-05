"""find_pickle_loads — Detect unsafe deserialization via pickle.

pickle.loads() and pickle.load() can execute arbitrary code when
deserializing untrusted data.

CWE-502: Deserialization of Untrusted Data
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor, get_node_name





class FindPickleLoads(PatternVisitor):

    """Detect unsafe pickle deserialization."""



    name = "find-pickle-loads"

    description = "Detects pickle.loads() and pickle.load() calls."

    category = "security"



    DANGEROUS_METHODS = {

        "pickle.load",

        "pickle.loads",

        "cPickle.load",

        "cPickle.loads",

        "_pickle.load",

        "_pickle.loads",

        "shelve.open",

        "dill.load",

        "dill.loads",

        "joblib.load",

    }



    def visit_Call(self, node: ast.Call):

        func_name = get_node_name(node.func)



        if func_name in self.DANGEROUS_METHODS:

            self.add_match(

                node,

                name=func_name,

                message=f"{func_name}() — unsafe deserialization, can execute arbitrary code",

                severity="error",

                metadata={

                    "function": func_name,

                    "cwe": "CWE-502",

                    "recommendation": "Use json.loads() or a safe serialization format for untrusted data",

                },

            )



        self.generic_visit(node)

