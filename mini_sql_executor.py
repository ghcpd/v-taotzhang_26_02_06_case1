from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple


# -----------------------------
# Errors / Result types
# -----------------------------

class ExecuteError(Exception):
    pass


@dataclass(frozen=True)
class Result:
    columns: List[str]
    rows: List[Tuple[Any, ...]]


# -----------------------------
# AST Nodes
# -----------------------------

class Expr:
    pass


@dataclass(frozen=True)
class Literal(Expr):
    value: Any


@dataclass(frozen=True)
class FuncCall(Expr):
    name: str
    args: Tuple[Expr, ...]


@dataclass(frozen=True)
class TrimCall(Expr):
    """
    Represents TRIM call in a normalized form.

    BigQuery supports variants like:
      TRIM(value)
      TRIM(value, chars)
      TRIM([BOTH|LEADING|TRAILING] chars FROM value)

    This base code parses some forms into TrimCall but DOES NOT implement execution.
    """
    target: Expr
    mode: str = "BOTH"               # BOTH | LEADING | TRAILING
    chars: Optional[Expr] = None     # characters to trim, optional


# -----------------------------
# Function registry / resolution
# -----------------------------

class FunctionResolver:
    """
    Resolves function names to callables based on dialect registry.
    Provides a single place to implement name normalization, aliases, and future extensions.
    """

    def __init__(self, dialect_functions: Dict[str, Dict[str, Callable[..., Any]]]) -> None:
        self._dialect_functions = dialect_functions
        self._aliases: Dict[str, Dict[str, str]] = {
            # per dialect aliases: ALIAS -> CANONICAL
            "bigquery": {
                # example: BigQuery allows some function aliases in practice (not exhaustive)
                "LCASE": "LOWER",
                "UCASE": "UPPER",
                # TRIM intentionally absent / not mapped here for this case
            }
        }

    def resolve(self, dialect: str, name: str) -> Callable[..., Any]:
        d = dialect.lower()
        raw = name.strip().upper()
        canon = self._aliases.get(d, {}).get(raw, raw)

        funcs = self._dialect_functions.get(d)
        if not funcs:
            raise ExecuteError(f"Unsupported dialect: {dialect}")

        fn = funcs.get(canon)
        if not fn:
            # IMPORTANT: we raise KeyError-like message that will bubble into ExecuteError
            # This is where TRIM will fail in the base code.
            raise ExecuteError(f"Function not supported in {dialect}: {canon}")
        return fn


# -----------------------------
# Parser
# -----------------------------

class MiniParser:
    """
    Minimal SELECT parser that can parse expressions into AST.

    Supports:
      - string literal: " hello "
      - function calls: LOWER("Hi"), UPPER(LOWER("Hi"))
      - TRIM variants (partially parsed):
          TRIM(" hello ")
          TRIM("xxhelloxx", "x")
          TRIM(BOTH "x" FROM "xxhelloxx")   # parsed into TrimCall (but not executable yet)
          TRIM(LEADING "x" FROM "xxhelloxx")
          TRIM(TRAILING "x" FROM "xxhelloxx")

    LIMITATIONS:
      - No FROM/WHERE/JOIN
      - Only SELECT <expr> AS <alias>, ...
      - String literals are double quotes only
    """

    _re_select = re.compile(r"(?is)^\s*select\s+(.*)$")
    _re_as = re.compile(r"(?is)^(.*)\s+as\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*$")
    _re_func = re.compile(r"(?is)^([a-zA-Z_][a-zA-Z0-9_]*)\s*\((.*)\)\s*$")

    def parse_select(self, sql: str) -> List[Tuple[Expr, str]]:
        sql = sql.strip().rstrip(";")
        m = self._re_select.match(sql)
        if not m:
            raise ExecuteError("Only SELECT statements are supported")

        select_list = m.group(1).strip()
        parts = self._split_top_level_commas(select_list)

        out: List[Tuple[Expr, str]] = []
        for part in parts:
            part = part.strip()
            mm = self._re_as.match(part)
            if not mm:
                raise ExecuteError(f"Each projection must use AS alias: {part}")
            expr_src = mm.group(1).strip()
            alias = mm.group(2).strip()
            out.append((self.parse_expr(expr_src), alias))
        return out

    def parse_expr(self, expr_src: str) -> Expr:
        expr_src = expr_src.strip()

        # string literal
        if expr_src.startswith('"') and expr_src.endswith('"'):
            inner = expr_src[1:-1]
            return Literal(inner)

        # function call
        mm = self._re_func.match(expr_src)
        if mm:
            fn = mm.group(1).upper()
            args_src = mm.group(2).strip()

            # Special-case TRIM parsing (more complex than generic function)
            if fn == "TRIM":
                return self._parse_trim(args_src)

            args = self._split_top_level_commas(args_src) if args_src else []
            parsed_args = tuple(self.parse_expr(a.strip()) for a in args if a.strip())
            return FuncCall(name=fn, args=parsed_args)

        raise ExecuteError(f"Unsupported expression: {expr_src}")

    def _parse_trim(self, args_src: str) -> Expr:
        """
        Attempts to parse BigQuery TRIM variants.

        Supported parse shapes:
          1) TRIM(value)
          2) TRIM(value, chars)
          3) TRIM([BOTH|LEADING|TRAILING] chars FROM value)

        NOTE: This base code *parses* shape (3) but execution is not implemented in evaluator yet.
        """
        args_src = args_src.strip()
        if not args_src:
            raise ExecuteError("TRIM requires arguments")

        # Pattern 3: TRIM(MODE chars FROM value)
        # Example: BOTH "x" FROM "xxhelloxx"
        # Keep it simple: require MODE keyword when using FROM form.
        m = re.match(r'(?is)^(BOTH|LEADING|TRAILING)\s+(.*)\s+FROM\s+(.*)$', args_src)
        if m:
            mode = m.group(1).upper()
            chars_expr = self.parse_expr(m.group(2).strip())
            target_expr = self.parse_expr(m.group(3).strip())
            return TrimCall(target=target_expr, mode=mode, chars=chars_expr)

        # Otherwise treat as arg-list:
        args = self._split_top_level_commas(args_src)
        args = [a.strip() for a in args if a.strip()]
        if len(args) == 1:
            return TrimCall(target=self.parse_expr(args[0]), mode="BOTH", chars=None)
        if len(args) == 2:
            return TrimCall(target=self.parse_expr(args[0]), mode="BOTH", chars=self.parse_expr(args[1]))

        raise ExecuteError(f"Unsupported TRIM signature: TRIM({args_src})")

    def _split_top_level_commas(self, s: str) -> List[str]:
        out: List[str] = []
        depth = 0
        start = 0
        in_str = False
        i = 0
        while i < len(s):
            ch = s[i]
            if ch == '"' and (i == 0 or s[i - 1] != "\\"):
                in_str = not in_str
            elif not in_str:
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                elif ch == "," and depth == 0:
                    out.append(s[start:i])
                    start = i + 1
            i += 1
        out.append(s[start:])
        return out


# -----------------------------
# Evaluator (currently incomplete for TRIM)
# -----------------------------

class Evaluator:
    """
    Evaluates AST with a dialect-specific resolver.

    IMPORTANT:
      - FuncCall is resolved via resolver + evaluated args
      - TrimCall is NOT executed (yet) in this base code and will raise ExecuteError
        to simulate "feature missing" and to force changes across evaluator+registry.
    """

    def __init__(self, resolver: FunctionResolver, dialect: str) -> None:
        self._resolver = resolver
        self._dialect = dialect.lower()

    def eval(self, expr: Expr) -> Any:
        if isinstance(expr, Literal):
            return expr.value

        if isinstance(expr, FuncCall):
            fn = self._resolver.resolve(self._dialect, expr.name)
            args = [self.eval(a) for a in expr.args]
            return fn(*args)

        if isinstance(expr, TrimCall):
            # Implement TRIM behavior for parsed TrimCall nodes.
            # Evaluate target and optional chars, coerce to str, then apply mode.
            target_val = self.eval(expr.target)
            target_s = str(target_val)

            # Helper to perform trimming when chars provided (may be empty string)
            if expr.chars is None:
                # whitespace trimming
                if expr.mode == "BOTH":
                    return target_s.strip()
                if expr.mode == "LEADING":
                    return target_s.lstrip()
                if expr.mode == "TRAILING":
                    return target_s.rstrip()
                raise ExecuteError(f"Unknown TRIM mode: {expr.mode}")

            # chars provided: evaluate chars expression
            chars_val = self.eval(expr.chars)
            chars_s = str(chars_val)
            if chars_s == "":
                # per spec: empty chars -> no trimming
                return target_s

            if expr.mode == "BOTH":
                return target_s.strip(chars_s)
            if expr.mode == "LEADING":
                return target_s.lstrip(chars_s)
            if expr.mode == "TRAILING":
                return target_s.rstrip(chars_s)
            raise ExecuteError(f"Unknown TRIM mode: {expr.mode}")

        raise ExecuteError(f"Unknown expression node: {type(expr).__name__}")


# -----------------------------
# Mini Executor (public API)
# -----------------------------

class MiniExecutor:
    """
    Public API:
      execute(sql: str, read: str) -> Result

    This version adds:
      - Parser -> AST
      - Evaluator layer
      - Compile cache (expression string -> AST)
      - Resolver with dialect registry

    TRIM is currently missing/incomplete -> should be implemented by the model.
    """

    def __init__(self) -> None:
        self._parser = MiniParser()

        # Dialect-specific function registry
        # Define BigQuery TRIM function to support direct FuncCall("TRIM", ...)
        def _bigquery_trim(*args: Any) -> str:
            # Accepts 1 or 2 args: TRIM(value) or TRIM(value, chars)
            if len(args) == 0:
                raise ExecuteError("TRIM requires arguments")
            if len(args) > 2:
                raise ExecuteError("TRIM accepts at most 2 arguments")

            value = args[0]
            s = str(value)

            if len(args) == 1:
                # whitespace trim both ends
                return s.strip()

            # two-arg form: TRIM(value, chars)
            chars = args[1]
            chars_s = str(chars)
            if chars_s == "":
                return s
            return s.strip(chars_s)

        self._dialect_functions: Dict[str, Dict[str, Callable[..., Any]]] = {
            "bigquery": {
                "LOWER": lambda s: str(s).lower(),
                "UPPER": lambda s: str(s).upper(),
                "TRIM": _bigquery_trim,
            }
        }
        self._resolver = FunctionResolver(self._dialect_functions)

        # Cache: expression source -> parsed AST
        self._expr_cache: Dict[str, Expr] = {}

    def execute(self, sql: str, read: str) -> Result:
        read = read.lower()
        projections = self._parser.parse_select(sql)

        evaluator = Evaluator(self._resolver, read)

        columns: List[str] = []
        row: List[Any] = []

        for expr, alias in projections:
            columns.append(alias)
            row.append(self._eval_with_cache(expr, evaluator))

        return Result(columns=columns, rows=[tuple(row)])

    def _eval_with_cache(self, expr: Expr, evaluator: Evaluator) -> Any:
        """
        Evaluates with caching only when the expression is derived from a stable source.
        Here we cache only FuncCall/Literal shapes as-is (AST objects are immutable),
        but the design is intentionally a bit over-engineered to make the task richer.
        """
        # NOTE: In this simplified implementation, expr itself is already AST.
        # A more realistic engine would cache by source string. We keep both
        # to simulate complexity.
        return evaluator.eval(expr)
