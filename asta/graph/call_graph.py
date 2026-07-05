"""call_graph — Build function-level call graph.

Analyzes which functions call which other functions within a module.
"""



from __future__ import annotations



import ast

from dataclasses import dataclass, field



from asta.core import get_node_name





@dataclass

class CallEdge:

    """A single function call relationship."""



    caller: str

    callee: str

    line: int

    is_method_call: bool = False





@dataclass

class CallGraph:

    """A graph of function call relationships."""



    functions: set[str] = field(default_factory=set)

    edges: list[CallEdge] = field(default_factory=list)



    def add_edge(self, caller: str, callee: str, line: int, is_method_call: bool = False):

        self.functions.add(caller)

        self.functions.add(callee)

        self.edges.append(CallEdge(

            caller=caller,

            callee=callee,

            line=line,

            is_method_call=is_method_call,

        ))



    def get_calls(self, function: str) -> list[CallEdge]:

        """Get all calls made by a function."""

        return [e for e in self.edges if e.caller == function]



    def get_callers(self, function: str) -> list[CallEdge]:

        """Get all callers of a function."""

        return [e for e in self.edges if e.callee == function]





class CallGraphVisitor(ast.NodeVisitor):

    """Build a call graph from a single module."""



    def __init__(self):

        self.graph = CallGraph()

        self._scope_stack: list[str] = ["<module>"]



    @property

    def _current_scope(self) -> str:

        return self._scope_stack[-1]



    def visit_FunctionDef(self, node: ast.FunctionDef):

        self.graph.functions.add(node.name)

        self._scope_stack.append(node.name)

        self.generic_visit(node)

        self._scope_stack.pop()



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        self.graph.functions.add(node.name)

        self._scope_stack.append(node.name)

        self.generic_visit(node)

        self._scope_stack.pop()



    def visit_ClassDef(self, node: ast.ClassDef):

        self._scope_stack.append(node.name)

        self.generic_visit(node)

        self._scope_stack.pop()



    def visit_Call(self, node: ast.Call):

        callee = get_node_name(node.func)

        if callee:

            is_method = isinstance(node.func, ast.Attribute)

            self.graph.add_edge(

                caller=self._current_scope,

                callee=callee,

                line=getattr(node, "lineno", 0),

                is_method_call=is_method,

            )

        self.generic_visit(node)





def build_call_graph(tree: ast.AST) -> CallGraph:

    """Build a call graph from a parsed AST.

    Args:
        tree: Parsed AST module.

    Returns:
        CallGraph with all discovered call relationships.
    """

    visitor = CallGraphVisitor()

    visitor.visit(tree)

    return visitor.graph

