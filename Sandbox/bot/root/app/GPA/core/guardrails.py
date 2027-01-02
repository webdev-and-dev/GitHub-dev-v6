from __future__ import annotations
from pathlib import Path
from typing import Iterable

AUTHORIZED_RELATIVE_ROOT = Path("Sandbox/bot/root/app/GPA")

class BoundaryError(ValueError):
    pass

def authorized_root(workspace: Path) -> Path:
    workspace = workspace.resolve()
    root = (workspace / AUTHORIZED_RELATIVE_ROOT).resolve()
    if not root.is_relative_to(workspace):
        raise BoundaryError("Authorized root resolves outside workspace")
    return root

def safe_path(root: Path, relative: str | Path) -> Path:
    rel = Path(relative)
    if rel.is_absolute() or ".." in rel.parts:
        raise BoundaryError(f"Unsafe relative path: {relative}")
    candidate = (root / rel).resolve()
    if candidate != root and not candidate.is_relative_to(root):
        raise BoundaryError(f"Path escapes GPA root: {relative}")
    # Existing symlink parents can redirect writes; resolve() above detects this.
    return candidate

def ensure_within(root: Path, paths: Iterable[Path]) -> None:
    root = root.resolve()
    for path in paths:
        resolved = path.resolve()
        if resolved != root and not resolved.is_relative_to(root):
            raise BoundaryError(f"Path outside authorized root: {path}")
