"""find_comprehensions — Detect list/dict/set comprehensions and generators.

Finds:
- List comprehensions (`[x for x in ...]`)
- Dict comprehensions (`{k: v for k, v in ...}`)
- Set comprehensions (`{x for x in ...}`)
- Generator expressions (`(x for x in ...)`)

Reports: complexity (number of for/if clauses), nested status.
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindComprehensions(PatternVisitor):

    """Detect all comprehension expressions."""



    name = "find-comprehensions"

    description = "Finds list/dict/set comprehensions and generator expressions."

    category = "visitor"



    def _analyze_comprehension(

        self,

        node: ast.AST,

        kind: str,

        generators: list[ast.comprehension],

    ):

                                                             

        for_count = len(generators)

        if_count = sum(len(gen.ifs) for gen in generators)

        complexity = for_count + if_count



                                         

        is_nested = False

        for child in ast.walk(node):

            if child is not node and isinstance(

                child, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)

            ):

                is_nested = True

                break



        source = ast.unparse(node)

        if len(source) > 80:

            source = source[:77] + "..."



        severity = "info"

        if complexity >= 4:

            severity = "warning"

        if is_nested:

            severity = "warning"



        self.add_match(

            node,

            name=kind,

            message=f"{kind}: {source}",

            severity=severity,

            metadata={

                "kind": kind,

                "for_count": for_count,

                "if_count": if_count,

                "complexity": complexity,

                "is_nested": is_nested,

                "source": source,

            },

        )



    def visit_ListComp(self, node: ast.ListComp):

        self._analyze_comprehension(node, "list_comprehension", node.generators)

        self.generic_visit(node)



    def visit_SetComp(self, node: ast.SetComp):

        self._analyze_comprehension(node, "set_comprehension", node.generators)

        self.generic_visit(node)



    def visit_DictComp(self, node: ast.DictComp):

        self._analyze_comprehension(node, "dict_comprehension", node.generators)

        self.generic_visit(node)



    def visit_GeneratorExp(self, node: ast.GeneratorExp):

        self._analyze_comprehension(node, "generator_expression", node.generators)

        self.generic_visit(node)

