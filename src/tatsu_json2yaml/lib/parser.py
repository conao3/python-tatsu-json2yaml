import json
from importlib.resources import files

import tatsu

from . import types


class JsonSemantics:
    def jsonobject(self, ast) -> types.JsonObject:
        return types.JsonObject({pair["key"].value: pair["value"] for pair in ast["pairs"]})

    def jsonarray(self, ast) -> types.JsonArray:
        return types.JsonArray(ast["elements"])

    def jsonstring(self, ast: str) -> types.JsonString:
        return types.JsonString(json.loads(ast))

    def jsonint(self, ast: str) -> types.JsonInt:
        return types.JsonInt(int(ast))

    def jsonfloat(self, ast: str) -> types.JsonFloat:
        return types.JsonFloat(float(ast), source=ast)

    def jsonsymbol(self, ast: str) -> types.JsonSymbol:
        return {"true": types.TRUE, "false": types.FALSE, "null": types.NULL}[ast]


class Parser:
    def __init__(self):
        self.grammar = files(__package__).joinpath("grammar.ebnf").read_text(encoding="utf-8")
        self.model = tatsu.compile(self.grammar, semantics=JsonSemantics())

    def read(self, inpt: str) -> types.JsonValue:
        result = self.model.parse(inpt)
        if not isinstance(result, types.JsonValue):
            raise ValueError(f"Unexpected result: {type(result)}, {result}")

        return result
