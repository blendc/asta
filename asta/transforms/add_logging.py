"""add_logging — Inject logging statements into functions.

Adds `logger.debug(f"Entering {function_name}(...)")` at the start
of every function body. Also ensures `import logging` and logger
setup are present.

Example:
    Before:
        def process(data):
            return data.upper()

    After:
        def process(data):
            logger.debug("Entering process(data)")
            return data.upper()
"""



from __future__ import annotations



import ast



from asta.core import PatternTransformer





class AddLogging(PatternTransformer):

    """Inject logging.debug() calls at the start of every function."""



    name = "add-logging"

    description = "Adds logger.debug() calls at the start of every function."



    def __init__(self, logger_name: str = "logger"):

        super().__init__()

        self.logger_name = logger_name



    def _make_log_call(self, func_name: str, arg_names: list[str]) -> ast.Expr:

        """Create a `logger.debug(f"Entering func_name(args)")` statement."""

        args_str = ", ".join(arg_names)

        log_message = f"Entering {func_name}({args_str})"



        log_call = ast.Expr(

            value=ast.Call(

                func=ast.Attribute(

                    value=ast.Name(id=self.logger_name, ctx=ast.Load()),

                    attr="debug",

                    ctx=ast.Load(),

                ),

                args=[ast.Constant(value=log_message)],

                keywords=[],

            )

        )

        return log_call



    def _transform_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef):

        arg_names = [arg.arg for arg in node.args.args if arg.arg != "self"]

        log_stmt = self._make_log_call(node.name, arg_names)



                                                                       

        if node.body and isinstance(node.body[0], ast.Expr):

            first = node.body[0]

            if (

                isinstance(first.value, ast.Call)

                and isinstance(first.value.func, ast.Attribute)

                and isinstance(first.value.func.value, ast.Name)

                and first.value.func.value.id == self.logger_name

                and first.value.func.attr == "debug"

            ):

                return self.generic_visit(node)



                                           

        insert_idx = 0

        if (

            node.body

            and isinstance(node.body[0], ast.Expr)

            and isinstance(node.body[0].value, ast.Constant)

            and isinstance(node.body[0].value.value, str)

        ):

            insert_idx = 1



        node.body.insert(insert_idx, log_stmt)

        self.add_change(node, f"Added logging to {node.name}()")

        return self.generic_visit(node)



    def visit_FunctionDef(self, node: ast.FunctionDef):

        return self._transform_function(node)



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        return self._transform_function(node)



    def visit_Module(self, node: ast.Module):

        """Ensure `import logging` and logger setup are present."""

        has_import = False

        has_logger = False



        for stmt in node.body:

            if isinstance(stmt, ast.Import):

                for alias in stmt.names:

                    if alias.name == "logging":

                        has_import = True

            if isinstance(stmt, ast.Assign):

                for target in stmt.targets:

                    if isinstance(target, ast.Name) and target.id == self.logger_name:

                        has_logger = True



        stmts_to_add = []



        if not has_import:

            import_stmt = ast.Import(names=[ast.alias(name="logging")])

            stmts_to_add.append(import_stmt)



        if not has_logger:

                                                  

            logger_stmt = ast.Assign(

                targets=[ast.Name(id=self.logger_name, ctx=ast.Store())],

                value=ast.Call(

                    func=ast.Attribute(

                        value=ast.Name(id="logging", ctx=ast.Load()),

                        attr="getLogger",

                        ctx=ast.Load(),

                    ),

                    args=[ast.Name(id="__name__", ctx=ast.Load())],

                    keywords=[],

                ),

                lineno=0,

            )

            stmts_to_add.append(logger_stmt)



        if stmts_to_add:

                                                                  

            insert_idx = 0

            for i, stmt in enumerate(node.body):

                if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):

                    insert_idx = i + 1

                elif isinstance(stmt, ast.ImportFrom) and stmt.module == "__future__":

                    insert_idx = i + 1

                else:

                    break



            for j, stmt in enumerate(stmts_to_add):

                node.body.insert(insert_idx + j, stmt)



        return self.generic_visit(node)

