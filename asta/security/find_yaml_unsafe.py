"""find_yaml_unsafe — Detect unsafe YAML loading.

yaml.load() without Loader=SafeLoader can execute arbitrary Python
objects embedded in YAML documents.

CWE-502: Deserialization of Untrusted Data
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor, get_node_name





class FindYamlUnsafe(PatternVisitor):

    """Detect yaml.load() without SafeLoader."""



    name = "find-yaml-unsafe"

    description = "Detects yaml.load() calls without Loader=SafeLoader."

    category = "security"



    SAFE_LOADERS = {"SafeLoader", "CSafeLoader", "BaseLoader"}



    def visit_Call(self, node: ast.Call):

        func_name = get_node_name(node.func)



        if func_name in ("yaml.load", "yaml.load_all"):

                                                         

            has_safe_loader = False

            for kw in node.keywords:

                if kw.arg == "Loader":

                    loader_name = get_node_name(kw.value)

                                                     

                    short_name = loader_name.split(".")[-1] if loader_name else ""

                    if short_name in self.SAFE_LOADERS:

                        has_safe_loader = True



            if not has_safe_loader:

                self.add_match(

                    node,

                    name=func_name,

                    message=f"{func_name}() without SafeLoader — can execute arbitrary code",

                    severity="error",

                    metadata={

                        "function": func_name,

                        "cwe": "CWE-502",

                        "recommendation": "Use yaml.safe_load() or yaml.load(data, Loader=yaml.SafeLoader)",

                    },

                )



                                              

        elif func_name in ("yaml.unsafe_load", "yaml.unsafe_load_all"):

            self.add_match(

                node,

                name=func_name,

                message=f"{func_name}() — explicitly unsafe YAML loading",

                severity="error",

                metadata={

                    "function": func_name,

                    "cwe": "CWE-502",

                    "recommendation": "Use yaml.safe_load() instead",

                },

            )



        self.generic_visit(node)

