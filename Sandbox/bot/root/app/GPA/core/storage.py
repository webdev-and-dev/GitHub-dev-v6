from pathlib import Path
from .guardrails import safe_relative_path, validate_text

class Storage:
    def __init__(self, root: Path, max_new_files=30, max_new_dirs=20, max_file_bytes=262144):
        self.root = root.resolve()
        self.max_new_files = max_new_files
        self.max_new_dirs = max_new_dirs
        self.max_file_bytes = max_file_bytes
        self.new_files = 0
        self.new_dirs = 0

    def resolve(self, relative):
        rel = safe_relative_path(relative)
        target = self.root / rel
        # Reject symlink components before resolving, including dangling symlinks.
        current = self.root
        for part in rel.parts:
            current = current / part
            if current.is_symlink():
                raise ValueError("Symlinks are forbidden")
        resolved = target.resolve()
        if resolved != self.root and self.root not in resolved.parents:
            raise ValueError("Path escapes GPA root")
        return resolved

    def mkdir(self, relative):
        target = self.resolve(relative)
        missing = 0
        probe = target
        while probe != self.root and not probe.exists():
            missing += 1
            probe = probe.parent
        if self.new_dirs + missing > self.max_new_dirs:
            raise ValueError("Directory creation limit exceeded")
        target.mkdir(parents=True, exist_ok=True)
        self.new_dirs += missing

    def write_text(self, relative, content, overwrite=False):
        content = validate_text(content, self.max_file_bytes)
        target = self.resolve(relative)
        if target.exists() and not overwrite:
            raise FileExistsError(relative)
        if not target.exists():
            if self.new_files >= self.max_new_files:
                raise ValueError("File creation limit exceeded")
            self.new_files += 1
        parent_rel = str(Path(relative).parent)
        if parent_rel != ".":
            self.mkdir(parent_rel)
        target = self.resolve(relative)
        target.write_text(content, encoding="utf-8")

    def read_text(self, relative, default=None):
        target = self.resolve(relative)
        if not target.exists():
            return default
        if not target.is_file():
            raise IsADirectoryError(relative)
        return target.read_text(encoding="utf-8")

    def delete(self, relative):
        target = self.resolve(relative)
        if target.is_dir():
            raise IsADirectoryError(relative)
        if target.exists():
            target.unlink()

    def move(self, source, destination):
        src, dst = self.resolve(source), self.resolve(destination)
        if not src.exists():
            raise FileNotFoundError(source)
        if dst.exists():
            raise FileExistsError(destination)
        parent_rel = str(Path(destination).parent)
        if parent_rel != ".":
            self.mkdir(parent_rel)
        src.rename(self.resolve(destination))
