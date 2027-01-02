from pathlib import Path

FIXED_RELATIVE_ROOT = Path("Sandbox/bot/root/app/GPA")

def authorized_root(workspace: Path) -> Path:
    workspace = workspace.resolve()
    root = (workspace / FIXED_RELATIVE_ROOT).resolve()
    if root == workspace or workspace not in root.parents:
        raise ValueError("Invalid GPA root")
    return root

def safe_relative_path(value: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Path must be a non-empty string")
    p = Path(value)
    if p.is_absolute() or ".." in p.parts:
        raise ValueError("Absolute paths and traversal are forbidden")
    if any(part.startswith(".git") for part in p.parts):
        raise ValueError("Git metadata paths are forbidden")
    return p

def validate_text(text: str, max_bytes=262144) -> str:
    if not isinstance(text, str):
        raise ValueError("Content must be text")
    if len(text.encode("utf-8")) > max_bytes:
        raise ValueError("Content too large")
    # Prevent common accidental secret/token disclosure in generated files.
    lowered = text.lower()
    forbidden = ("-----begin private key-----", "ghp_", "github_pat_", "sk-or-v1-")
    if any(token in lowered for token in forbidden):
        raise ValueError("Potential secret material detected")
    return text

def validate_operation(operation: dict) -> dict:
    if not isinstance(operation, dict):
        raise ValueError("Operation must be an object")
    action = operation.get("action")
    if action not in {"create", "update", "move", "delete", "mkdir"}:
        raise ValueError("Unsupported action")
    operation = dict(operation)
    operation["path"] = str(safe_relative_path(operation.get("path", "")))
    if action == "move":
        operation["destination"] = str(safe_relative_path(operation.get("destination", "")))
    if action in {"create", "update"}:
        operation["content"] = validate_text(operation.get("content", ""))
    return operation
