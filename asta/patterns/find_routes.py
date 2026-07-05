"""find_routes — Detect web framework route/endpoint definitions.

Supports:
- Flask: @app.route(), @blueprint.route()
- FastAPI: @app.get(), @app.post(), @router.get(), etc.
- Django: path(), re_path() in urlpatterns
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindRoutes(PatternVisitor):

    """Detect web framework route definitions."""



    name = "find-routes"

    description = "Detects Flask, FastAPI, and Django route definitions."

    category = "pattern"



    HTTP_METHODS = {"get", "post", "put", "patch", "delete", "head", "options"}



    def visit_FunctionDef(self, node: ast.FunctionDef):

        self._check_decorators(node)

        self.generic_visit(node)



    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):

        self._check_decorators(node)

        self.generic_visit(node)



    def _check_decorators(self, node: ast.FunctionDef | ast.AsyncFunctionDef):

        for dec in node.decorator_list:

            if not isinstance(dec, ast.Call):

                continue



            func = dec.func

            route_info = self._parse_route_decorator(func, dec)

            if route_info:

                framework, method, path = route_info

                self.add_match(

                    dec,

                    name=node.name,

                    message=f"[{framework}] {method} {path} → {node.name}()",

                    metadata={

                        "pattern": "route",

                        "framework": framework,

                        "method": method,

                        "path": path,

                        "handler": node.name,

                        "is_async": isinstance(node, ast.AsyncFunctionDef),

                    },

                )



    def _parse_route_decorator(

        self, func: ast.AST, call: ast.Call

    ) -> tuple[str, str, str] | None:

        """Parse a route decorator and return (framework, method, path)."""



        if isinstance(func, ast.Attribute):

            attr = func.attr



                                        

            if attr == "route":

                path = self._get_first_string_arg(call)

                methods = self._get_methods_kwarg(call)

                method = ", ".join(methods) if methods else "GET"

                return ("Flask", method, path)



                                                               

            if attr in self.HTTP_METHODS:

                path = self._get_first_string_arg(call)

                return ("FastAPI", attr.upper(), path)



        return None



    def _get_first_string_arg(self, call: ast.Call) -> str:

        """Get the first string argument from a call."""

        if call.args and isinstance(call.args[0], ast.Constant) and isinstance(call.args[0].value, str):

            return call.args[0].value

        return "<dynamic>"



    def _get_methods_kwarg(self, call: ast.Call) -> list[str]:

        """Get methods from methods=["GET", "POST"] keyword argument."""

        for kw in call.keywords:

            if kw.arg == "methods" and isinstance(kw.value, ast.List):

                methods = []

                for elt in kw.value.elts:

                    if isinstance(elt, ast.Constant) and isinstance(elt.value, str):

                        methods.append(elt.value)

                return methods

        return []



    def visit_Assign(self, node: ast.Assign):

        """Detect Django urlpatterns."""

        for target in node.targets:

            if isinstance(target, ast.Name) and target.id == "urlpatterns":

                if isinstance(node.value, ast.List):

                    for elt in node.value.elts:

                        if isinstance(elt, ast.Call):

                            self._check_django_path(elt)

        self.generic_visit(node)



    def _check_django_path(self, call: ast.Call):

        """Check a Django path() or re_path() call."""

        func_name = ""

        if isinstance(call.func, ast.Name):

            func_name = call.func.id



        if func_name in ("path", "re_path"):

            path = self._get_first_string_arg(call)

            view = ast.unparse(call.args[1]) if len(call.args) > 1 else "<unknown>"

            self.add_match(

                call,

                name=view,

                message=f"[Django] {path} → {view}",

                metadata={

                    "pattern": "route",

                    "framework": "Django",

                    "path": path,

                    "view": view,

                },

            )

