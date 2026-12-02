"""Parse-tree transformer and JSON serializer for variant 10."""

import json
from lark import Transformer, v_args
from lark.exceptions import LarkError, VisitError
from src.grammar import create_parser

BINARY_BASE = 2
JSON_INDENT = 2


class ConfigSyntaxError(Exception):
    """Raised when input configuration has syntax or semantic errors."""


@v_args(inline=True)
class ConfigTransformer(Transformer):
    """Transform Lark parse tree into Python data structures."""

    def __init__(self):
        """Initialize constant storage."""
        super().__init__()
        self.constants = {}

    def number(self, token):
        """Convert binary literal token to integer."""
        return int(str(token), BINARY_BASE)

    def empty_array(self):
        """Convert empty array literal into an empty Python list."""
        return []

    def array(self, *items):
        """Convert array elements into a Python list."""
        return list(items)

    def const_ref(self, name_token):
        """Resolve constant reference by name."""
        name = str(name_token)
        if name not in self.constants:
            raise ConfigSyntaxError(f"Undefined constant: {name}")
        return self.constants[name]

    def const_decl(self, name_token, val):
        """Store constant declaration in symbol table."""
        self.constants[str(name_token)] = val
        return None

    def start(self, *items):
        """Return root value or declared constants map."""
        values = [item for item in items if item is not None]
        if values:
            return values[-1]
        return dict(self.constants)


def translate_to_data(source_text):
    """Parse configuration text and evaluate all constants."""
    parser = create_parser()
    try:
        tree = parser.parse(source_text)
        return ConfigTransformer().transform(tree)
    except VisitError as exc:
        raise ConfigSyntaxError(str(exc.orig_exc)) from exc
    except LarkError as exc:
        raise ConfigSyntaxError(str(exc)) from exc


def translate_to_json(source_text):
    """Convert configuration source text into formatted JSON string."""
    data = translate_to_data(source_text)
    return json.dumps(data, indent=JSON_INDENT, ensure_ascii=False)