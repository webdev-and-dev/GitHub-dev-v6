from __future__ import annotations
import json, shutil
from pathlib import Path
from .guardrails import safe_path, BoundaryError

class Storage:
    def __init__(self, root: Path, max_new_files=100, max_new_dirs=100):
        self.root = root.resolve()
        self.max_new_files = max_new_files
        self.max_new_dirs = max_new_dirs
        self.new_files = 0
        self.new_dirs = 0
        self.root.mkdir(parents=True, exist_ok=True)

    def _target(self, rel):
        return safe_path(self.root, rel)

    def _mkdirs(self, parent: Path):
        missing = []
        cur = parent
        while cur != self.root and not cur.exists():
            missing.append(cur)
            cur = cur.parent
        if len(missing) + self.new_dirs > self.max_new_dirs:
            raise BoundaryError("Per-run directory creation limit reached")
        parent.mkdir(parents=True, exist_ok=True)
        self.new_dirs += len(missing)

    def write_text(self, rel, content: str):
        path = self._target(rel)
        existed = path.exists()
        if not existed and self.new_files >= self.max_new_files:
            raise BoundaryError("Per-run file creation limit reached")
        self._mkdirs(path.parent)
        path.write_text(content, encoding="utf-8")
        if not existed:
            self.new_files += 1
        return path

    def write_json(self, rel, value):
        path = self._target(rel)
        existed = path.exists()
        if not existed and self.new_files >= self.max_new_files:
            raise BoundaryError("Per-run file creation limit reached")
        self._mkdirs(path.parent)
        path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
        if not existed:
            self.new_files += 1
        return path

    def read_text(self, rel, default=""):
        path = self._target(rel)
        return path.read_text(encoding="utf-8") if path.is_file() else default

    def list_files(self, rel="."):
        path = self._target(rel)
        return sorted(str(p.relative_to(self.root)) for p in path.rglob("*") if p.is_file())

    def move(self, source, destination):
        src, dst = self._target(source), self._target(destination)
        if not src.exists():
            raise FileNotFoundError(source)
        self._mkdirs(dst.parent)
        if dst.exists():
            raise FileExistsError(destination)
        shutil.move(str(src), str(dst))

    def delete(self, rel):
        path = self._target(rel)
        if path.is_dir():
            shutil.rmtree(path)
        elif path.exists():
            path.unlink()
