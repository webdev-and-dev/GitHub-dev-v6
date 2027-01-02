from __future__ import annotations
import ast

def validate_generated_text(text: str, max_chars=30000) -> str:
    if not isinstance(text, str):
        raise TypeError("Generated content must be text")
    if len(text) > max_chars:
        raise ValueError("Generated content exceeds size limit")
    if "\x00" in text:
        raise ValueError("NUL bytes are not allowed")
    return text

def inspect_python_source(source: str) -> dict:
    """Syntax-check only. Never executes generated code."""
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return {"valid_syntax": False, "error": str(exc), "executable": False}
    return {"valid_syntax": True, "top_level_nodes": len(tree.body), "executable": False,
            "note": "Stored as inert text; GPA never executes generated source."}
