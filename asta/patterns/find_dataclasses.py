"""find_dataclasses — Detect dataclass usage and analyze fields.

Finds:
- @dataclass decorated classes
- @dataclass(frozen=True) immutable dataclasses
- NamedTuple subclasses
- TypedDict definitions
- Pydantic BaseModel subclasses
"""



from __future__ import annotations



import ast



from asta.core import PatternVisitor





class FindDataclasses(PatternVisitor):

    """Detect dataclass and similar structured data patterns."""



    name = "find-dataclasses"

    description = "Finds @dataclass, NamedTuple, TypedDict, and Pydantic models."

    category = "pattern"



    def visit_ClassDef(self, node: ast.ClassDef):

                                         

        for dec in node.decorator_list:

            dec_name = ""

            dec_args = {}



            if isinstance(dec, ast.Name):

                dec_name = dec.id

            elif isinstance(dec, ast.Attribute):

                dec_name = dec.attr

            elif isinstance(dec, ast.Call):

                if isinstance(dec.func, ast.Name):

                    dec_name = dec.func.id

                elif isinstance(dec.func, ast.Attribute):

                    dec_name = dec.func.attr

                                                       

                for kw in dec.keywords:

                    if isinstance(kw.value, ast.Constant):

                        dec_args[kw.arg] = kw.value.value



            if dec_name == "dataclass":

                fields = self._extract_fields(node)

                frozen = dec_args.get("frozen", False)

                slots = dec_args.get("slots", False)



                modifier = ""

                if frozen:

                    modifier = "frozen "

                if slots:

                    modifier += "slots "



                self.add_match(

                    node,

                    name=node.name,

                    message=f"@dataclass {modifier}{node.name} — {len(fields)} fields",

                    metadata={

                        "pattern": "dataclass",

                        "kind": "dataclass",

                        "class": node.name,

                        "fields": fields,

                        "frozen": frozen,

                        "slots": slots,

                    },

                )



                                                                 

        for base in node.bases:

            base_name = ""

            if isinstance(base, ast.Name):

                base_name = base.id

            elif isinstance(base, ast.Attribute):

                base_name = base.attr



            if base_name == "NamedTuple":

                fields = self._extract_fields(node)

                self.add_match(

                    node,

                    name=node.name,

                    message=f"NamedTuple {node.name} — {len(fields)} fields",

                    metadata={

                        "pattern": "dataclass",

                        "kind": "named_tuple",

                        "class": node.name,

                        "fields": fields,

                    },

                )

            elif base_name == "TypedDict":

                fields = self._extract_fields(node)

                self.add_match(

                    node,

                    name=node.name,

                    message=f"TypedDict {node.name} — {len(fields)} fields",

                    metadata={

                        "pattern": "dataclass",

                        "kind": "typed_dict",

                        "class": node.name,

                        "fields": fields,

                    },

                )

            elif base_name == "BaseModel":

                fields = self._extract_fields(node)

                self.add_match(

                    node,

                    name=node.name,

                    message=f"Pydantic BaseModel {node.name} — {len(fields)} fields",

                    metadata={

                        "pattern": "dataclass",

                        "kind": "pydantic_model",

                        "class": node.name,

                        "fields": fields,

                    },

                )



        self.generic_visit(node)



    def _extract_fields(self, node: ast.ClassDef) -> list[dict]:

        """Extract field definitions from a dataclass/NamedTuple body."""

        fields = []

        for item in node.body:

            if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):

                field_info = {

                    "name": item.target.id,

                    "annotation": ast.unparse(item.annotation),

                    "has_default": item.value is not None,

                }

                if item.value is not None:

                    field_info["default"] = ast.unparse(item.value)

                fields.append(field_info)

        return fields

