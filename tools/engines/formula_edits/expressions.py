"""Read the exact scalar and polynomial expressions used in chart certificates."""

import ast
from functools import lru_cache
import operator

import sympy as sp


OPERATIONS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
              ast.Div: operator.truediv, ast.Pow: operator.pow}


def expression_node(node):
    if isinstance(node, ast.Name):
        return sp.I if node.id == "I" else sp.Symbol(node.id)
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return sp.Integer(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = expression_node(node.operand)
        return -value if isinstance(node.op, ast.USub) else value
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATIONS:
        return OPERATIONS[type(node.op)](expression_node(node.left), expression_node(node.right))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
        if node.func.id == "sqrt" and len(node.args) == 1:
            return sp.sqrt(expression_node(node.args[0]))
        if node.func.id == "CRootOf" and len(node.args) == 2:
            return sp.CRootOf(*(expression_node(arg) for arg in node.args))
    raise ValueError("Expected an exact algebraic chart expression")


@lru_cache(maxsize=1024)
def read_expression(text):
    return expression_node(ast.parse(text, mode="eval").body)
