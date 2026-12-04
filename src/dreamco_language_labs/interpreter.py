import ast
import operator
_ALLOWED={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv}
def evaluate(source: str) -> float:
    if len(source)>256: raise ValueError("expression too long")
    try: tree=ast.parse(source,mode="eval")
    except SyntaxError as exc: raise ValueError("invalid expression") from exc
    def visit(node):
        if isinstance(node,ast.Expression):return visit(node.body)
        if isinstance(node,ast.Constant) and isinstance(node.value,(int,float)):return float(node.value)
        if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
            value=visit(node.operand);return value if isinstance(node.op,ast.UAdd) else -value
        if isinstance(node,ast.BinOp) and type(node.op) in _ALLOWED:
            left,right=visit(node.left),visit(node.right)
            if isinstance(node.op,ast.Div) and right==0:raise ValueError("division by zero")
            return _ALLOWED[type(node.op)](left,right)
        raise ValueError("unsupported expression")
    return visit(tree)
