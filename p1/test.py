

import ast
import sys
from pathlib import Path


def chunk(source: str) -> dict[str, list[tuple[str, str]]]:
    """Split classes and top-level functions into recursive source chunks."""
    tree = ast.parse(source)
    lines = source.splitlines()
    chunks: dict[str, list[tuple[str, str]]] = {}

    def node_start(node: ast.AST) -> int:
        return min(
            [getattr(node, "lineno", getattr(node, "end_lineno", 1))]
            + [
                decorator.lineno
                for decorator in getattr(node, "decorator_list", [])
            ]
        )

    def direct_functions(node: ast.AST) -> list[ast.FunctionDef | ast.AsyncFunctionDef]:
        found: list[ast.FunctionDef | ast.AsyncFunctionDef] = []

        def visit(statement: ast.AST) -> None:
            if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef)):
                found.append(statement)
                return
            if isinstance(statement, ast.ClassDef):
                return
            for child in ast.iter_child_nodes(statement):
                visit(child)

        for statement in getattr(node, "body", []):
            visit(statement)
        return found

    def function_chunks(
        function: ast.FunctionDef | ast.AsyncFunctionDef,
        kind: str,
    ) -> list[tuple[str, str]]:
        nested = direct_functions(function)
        start = node_start(function)
        end = function.end_lineno or function.lineno
        result: list[tuple[str, str]] = []

        if not nested:
            result.append((kind, "\n".join(lines[start - 1:end]).rstrip()))
            return result

        first_nested = node_start(nested[0])
        header = "\n".join(lines[start - 1:first_nested - 1]).rstrip()
        if header:
            result.append((kind, header))

        for nested_function in nested:
            nested_kind = f"inner function {nested_function.name}"
            result.extend(function_chunks(nested_function, nested_kind))

        last_nested = nested[-1]
        trailing_start = (last_nested.end_lineno or last_nested.lineno) + 1
        if trailing_start <= end:
            trailing = "\n".join(lines[trailing_start - 1:end]).rstrip()
            if trailing:
                result.append(("trailing function elements", trailing))

        return result

    for cls in (node for node in tree.body if isinstance(node, ast.ClassDef)):
        methods = [
            node
            for node in cls.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        ]
        class_chunks: list[str] = []

        if methods:
            first_method = methods[0]
            first_line = min(
                [first_method.lineno]
                + [decorator.lineno for decorator in first_method.decorator_list]
            )
            header_end = first_line - 1
        else:
            header_end = cls.end_lineno or cls.lineno

        header = "\n".join(lines[cls.lineno - 1:header_end])
        class_chunks.append(("header/comments/data members", header.rstrip()))

        for method in methods:
            class_chunks.extend(function_chunks(method, f"method {method.name}"))

        if methods:
            last_method = methods[-1]
            trailing_start = (last_method.end_lineno or last_method.lineno) + 1
            trailing = "\n".join(lines[trailing_start - 1:cls.end_lineno or cls.lineno])
            trailing = trailing.lstrip("\n").rstrip()
            if trailing:
                class_chunks.append(("trailing/comments/data members", trailing))

        chunks[cls.name] = class_chunks

    for function in (
        node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ):
        chunks[f"function {function.name}"] = function_chunks(
            function,
            f"function {function.name}",
        )

    return chunks


if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "target.py")
    chunks = chunk(path.read_text())

    for class_name, class_chunks in chunks.items():
        print(f"[{class_name}]")
        for index, chunk in enumerate(class_chunks):
            kind, content = chunk
            print(f"--- chunk {index + 1}: {kind} ---")
            print(content)