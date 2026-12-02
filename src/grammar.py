"""Lark grammar definition for educational config language (variant 10)."""

from lark import Lark

CONFIG_GRAMMAR = r"""
start: const_decl* value?

const_decl: NAME ":" value

?value: BIN_NUMBER -> number
      | array
      | const_ref

array: "<<" ">>" -> empty_array
     | "<<" value ("," value)* ","? ">>" -> array

const_ref: "?" "[" NAME "]"

BIN_NUMBER: /0[bB][01]+/
NAME: /[A-Z]+/
COMMENT: /=begin[\s\S]*?=end/

%import common.WS
%ignore WS
%ignore COMMENT
"""


def create_parser():
    """Build and return a configured LALR Lark parser instance."""
    return Lark(CONFIG_GRAMMAR, start="start", parser="lalr")