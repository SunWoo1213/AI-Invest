import ast
import operator

from langchain_community.tools import DuckDuckGoSearchResults
from langchain_core.tools import tool

# DuckDuckGo 검색은 외부 서비스라 실패할 수 있다(차단·DNS·라이브러리 백엔드 변경 등).
# 예외가 에이전트 밖으로 새면 리포트 파이프라인 전체가 중단되므로, 실패는 문자열로 돌려주고
# 에이전트가 이미 수집된 데이터만으로 계속 진행하게 한다.
_ddg_search = DuckDuckGoSearchResults()


@tool("search_tool")
def search_tool(query: str) -> str:
    """A wrapper around DuckDuckGo Search. Useful for when you need to answer questions about current events or look up specific facts on the internet. Input should be a search query."""
    try:
        return _ddg_search.invoke(query)
    except Exception as exc:  # noqa: BLE001 - 외부 검색 실패는 모두 같은 방식으로 처리한다
        return (
            f"Search unavailable ({type(exc).__name__}). "
            "Do not guess; use only the market data already provided."
        )

_BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
_MAX_EXPRESSION_LENGTH = 200


def _evaluate(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPS:
        return _BINARY_OPS[type(node.op)](_evaluate(node.left), _evaluate(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_evaluate(node.operand))
    raise ValueError("only numbers, + - * / and parentheses are allowed")


@tool
def calculator_tool(expression: str) -> str:
    """Calculate the result of an arithmetic expression using + - * / and parentheses (e.g. '150 * 1.2')."""
    if len(expression) > _MAX_EXPRESSION_LENGTH:
        return "Error: Expression is too long."
    try:
        return str(_evaluate(ast.parse(expression, mode="eval").body))
    except (SyntaxError, ValueError, ZeroDivisionError, OverflowError) as exc:
        return f"Error computing expression: {exc}"


tools = [search_tool, calculator_tool]
