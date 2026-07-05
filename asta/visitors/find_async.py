"""find_async — Detect async/await patterns.

Finds:
- `async def` functions
- `await` expressions
- `async for` loops
- `async with` context managers

Useful for understanding async architecture.
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindAsync(PatternVisitor):

    """Detect all async/await patterns."""



    name = "find-async"

    description = "Finds async functions, await expressions, async for, and async with."

    category = "visitor"



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        self.add_match(

            node,

            name=node.name,

            message=f"async def {node.name}()",

            metadata={"kind": "async_function"},

        )

        self.generic_visit(node)



    def visit_Await(self, node: ast.Await):

        awaited = ast.unparse(node.value)

        if len(awaited) > 60:

            awaited = awaited[:57] + "..."



        self.add_match(

            node,

            name="await",

            message=f"await {awaited}",

            metadata={"kind": "await", "expression": awaited},

        )

        self.generic_visit(node)



    def visit_AsyncFor(self, node: ast.AsyncFor):

        target = ast.unparse(node.target)

        iter_expr = ast.unparse(node.iter)



        self.add_match(

            node,

            name="async_for",

            message=f"async for {target} in {iter_expr}",

            metadata={"kind": "async_for", "target": target, "iter": iter_expr},

        )

        self.generic_visit(node)



    def visit_AsyncWith(self, node: ast.AsyncWith):

        items = []

        for item in node.items:

            expr = ast.unparse(item.context_expr)

            alias = ast.unparse(item.optional_vars) if item.optional_vars else None

            items.append({"expression": expr, "alias": alias})



        items_str = ", ".join(

            f"{i['expression']} as {i['alias']}" if i["alias"] else i["expression"]

            for i in items

        )



        self.add_match(

            node,

            name="async_with",

            message=f"async with {items_str}",

            metadata={"kind": "async_with", "items": items},

        )

        self.generic_visit(node)

