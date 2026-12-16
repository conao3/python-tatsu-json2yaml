import json
import re

import tatsu.codegen

from . import types

_PLAIN_KEY = re.compile(r"[a-zA-Z_][a-zA-Z0-9_-]*")
_RESERVED_KEYS = {"false", "n", "no", "null", "off", "on", "true", "y", "yes"}
_YAML_ESCAPES = re.compile(r"[\x7f-\x9f\u2028\u2029\ufffe\uffff]")
_SURROGATES = re.compile(r"[\ud800-\udfff]")


def indent(text: str) -> str:
    return "\n".join(f"  {line}" for line in text.split("\n"))


def _quote(value: str) -> str:
    if _SURROGATES.search(value):
        raise ValueError("Cannot write a JSON string with an unpaired surrogate as YAML.")

    # YAML treats some Unicode characters as line breaks or disallows them literally.
    return _YAML_ESCAPES.sub(
        lambda match: f"\\u{ord(match[0]):04x}",
        json.dumps(value, ensure_ascii=False),
    )


def _key(value: str) -> str:
    if _PLAIN_KEY.fullmatch(value) and value.lower() not in _RESERVED_KEYS:
        return value
    return _quote(value)


def _mapping_entry(key: str, rendered: str, block: bool) -> str:
    key = _key(key)
    # Implicit YAML keys are limited to 1024 characters.
    prefix = f"? {key}\n:" if len(key) > 1024 else f"{key}:"
    return f"{prefix}\n{indent(rendered)}" if block else f"{prefix} {rendered}"


class Json2YamlGenerator(tatsu.codegen.CodeGenerator):
    def _find_renderer_class(self, node):
        for cls in node.__class__.__mro__:
            if renderer := getattr(self, cls.__name__, None):
                return renderer

    class JsonObject(tatsu.codegen.ModelRenderer):
        template = "{form}"

        def render_fields(self, fields):
            fields["form"] = (
                "\n".join(
                    _mapping_entry(
                        key,
                        self.rend(value),
                        isinstance(value, (types.JsonObject, types.JsonArray))
                        and bool(value.value),
                    )
                    for key, value in self.value.items()
                )
                or "{}"
            )

    class JsonArray(tatsu.codegen.ModelRenderer):
        template = "{form}"

        def render_fields(self, fields):
            fields["form"] = (
                "\n".join(f"- {indent(self.rend(value))[2:]}" for value in self.value) or "[]"
            )

    class JsonString(tatsu.codegen.ModelRenderer):
        template = "{form}"

        def render_fields(self, fields):
            fields["form"] = _quote(self.value)

    class JsonNumber(tatsu.codegen.ModelRenderer):
        template = "{value}"

    class JsonFloat(tatsu.codegen.ModelRenderer):
        template = "{form}"

        def render_fields(self, fields):
            # Use the original digits rather than round through a Python float.
            source = self.node.source or str(self.value)
            mantissa, marker, exponent = source.lower().partition("e")
            if marker:
                # Also work with YAML loaders that need a decimal point and exponent sign.
                mantissa += "" if "." in mantissa else ".0"
                exponent = exponent if exponent.startswith(("+", "-")) else f"+{exponent}"
                source = f"{mantissa}e{exponent}"
            fields["form"] = source

    class JsonSymbol(tatsu.codegen.ModelRenderer):
        template = "{value}"
