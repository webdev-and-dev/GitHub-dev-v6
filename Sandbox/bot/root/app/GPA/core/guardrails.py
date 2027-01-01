
# -*- coding: utf-8 -*-

"""
GPA Guardrails v4
全球警察總局安全監督系統

檔案：
- 單檔最大 1 GiB
- 每次最多建立 100 個檔案

資料夾：
- 每次最多建立 100 個資料夾
- 支援多層資料夾
- 自動建立必要的父資料夾

Sandbox：
- Python / YAML / Binary 僅限 sandbox/
- AI 程式碼必須使用隔離執行器
- 禁止存取 Sandbox 以外的 Repository 檔案

安全：
- 禁止修改或讀取 Secrets
- 禁止路徑穿越
- 禁止符號連結
"""

from pathlib import Path


class Guardrails:

    VERSION = "4.0"

    MAX_FILE_SIZE = 1024 * 1024 * 1024
    MAX_FILES_PER_RUN = 100
    MAX_DIRECTORIES_PER_RUN = 100

    ALLOWED_DIRECTORIES = {
        "bulletins",
        "departments",
        "reports",
        "logs",
        "data",
        "sandbox"
    }

    SANDBOX_ONLY_EXTENSIONS = {
        ".py",
        ".yml",
        ".yaml",
        ".sh",
        ".exe",
        ".dll",
        ".so",
        ".dylib",
        ".bin",
        ".dat",
        ".class",
        ".jar",
        ".wasm"
    }

    FORBIDDEN_NAMES = {
        ".env",
        ".env.local",
        "credentials.json",
        "secrets.json",
        "token.txt",
        "id_rsa",
        "id_ed25519"
    }

    FORBIDDEN_OPERATIONS = {
        "modify_secrets",
        "read_secrets",
        "modify_github_permissions",
        "modify_production_workflows",
        "push_outside_gpa"
    }

    def __init__(self, base_dir, config):

        self.base_dir = Path(base_dir).resolve()
        self.config = config

        self.created_files = 0
        self.created_directories = 0

    # --------------------------------------------------
    # 環境檢查
    # --------------------------------------------------

    def verify_environment(self):

        if not self.base_dir.exists():
            raise RuntimeError("GPA 根目錄不存在")

        if not self.base_dir.is_dir():
            raise RuntimeError("GPA 根目錄不是資料夾")

        required = [
            "core",
            "config",
            "data",
            "logs",
            "sandbox",
            "bulletins",
            "departments",
            "reports"
        ]

        for name in required:
            path = self.base_dir / name

            if path.is_symlink():
                raise PermissionError(
                    f"禁止使用符號連結：{name}"
                )

            if not path.exists():
                path.mkdir(parents=False)

            if not path.is_dir():
                raise RuntimeError(
                    f"必要路徑不是資料夾：{name}"
                )

        return True

    # --------------------------------------------------
    # 相對路徑檢查
    # --------------------------------------------------

    def validate_relative_path(self, relative_path):

        raw = str(relative_path)

        if not raw or "\x00" in raw:
            raise PermissionError("無效路徑")

        normalized = raw.replace("\\", "/")

        if normalized.startswith("/"):
            raise PermissionError("禁止絕對路徑")

        parts = normalized.split("/")

        if any(part in ("", ".", "..") for part in parts):
            raise PermissionError(
                "禁止空白路徑、點路徑或路徑穿越"
            )

        if parts[0] not in self.ALLOWED_DIRECTORIES:
            raise PermissionError(
                "不允許存取此 GPA 目錄"
            )

        for part in parts:

            if part in self.FORBIDDEN_NAMES:
                raise PermissionError(
                    "禁止存取敏感檔案名稱"
                )

        return Path(*parts)

    # --------------------------------------------------
    # 完整路徑檢查
    # --------------------------------------------------

    def validate_path(self, relative_path):

        relative = self.validate_relative_path(
            relative_path
        )

        current = self.base_dir

        for part in relative.parts:

            current = current / part

            if current.is_symlink():
                raise PermissionError(
                    "禁止透過符號連結存取路徑"
                )

        target = self.base_dir / relative

        resolved = target.resolve(strict=False)

        try:
            resolved.relative_to(self.base_dir)

        except ValueError:
            raise PermissionError(
                "路徑超出 GPA 根目錄"
            )

        return target

    # --------------------------------------------------
    # Sandbox 檔案類型限制
    # --------------------------------------------------

    def check_sandbox_permission(self, target):

        relative = target.relative_to(self.base_dir)

        extension = target.suffix.lower()

        if extension in self.SANDBOX_ONLY_EXTENSIONS:

            if relative.parts[0] != "sandbox":
                raise PermissionError(
                    "Python、YAML、Shell 及二進位檔"
                    "只能在 sandbox/ 建立"
                )

    # --------------------------------------------------
    # 建立資料夾計數
    # --------------------------------------------------

    def _create_directory(self, directory):

        if directory.exists():
            if not directory.is_dir():
                raise PermissionError(
                    "目標路徑不是資料夾"
                )
            return False

        if self.created_directories >= self.MAX_DIRECTORIES_PER_RUN:
            raise PermissionError(
                "本次已達 100 個新資料夾上限"
            )

        directory.mkdir()

        self.created_directories += 1

        return True

    # --------------------------------------------------
    # 自動建立父資料夾
    # --------------------------------------------------

    def _ensure_parent_directories(self, target):

        relative = target.parent.relative_to(
            self.base_dir
        )

        current = self.base_dir

        for part in relative.parts:

            current = current / part

            if current.is_symlink():
                raise PermissionError(
                    "禁止建立於符號連結之下"
                )

            if not current.exists():
                self._create_directory(current)

            elif not current.is_dir():
                raise PermissionError(
                    "父路徑不是資料夾"
                )

    # --------------------------------------------------
    # 公開資料夾建立功能
    # --------------------------------------------------

    def create_directory(self, relative_path):

        target = self.validate_path(relative_path)

        current = self.base_dir

        for part in target.relative_to(self.base_dir).parts:

            current = current / part

            if current.is_symlink():
                raise PermissionError(
                    "禁止使用符號連結"
                )

            if not current.exists():
                self._create_directory(current)

            elif not current.is_dir():
                raise PermissionError(
                    "目標路徑不是資料夾"
                )

        return True

    # --------------------------------------------------
    # 檔案建立數量
    # --------------------------------------------------

    def check_file_limit(self, target):

        if not target.exists():

            if self.created_files >= self.MAX_FILES_PER_RUN:
                raise PermissionError(
                    "本次已達 100 個新檔案上限"
                )

            self.created_files += 1

    # --------------------------------------------------
    # 檔案大小
    # --------------------------------------------------

    def check_size(self, size):

        if size > self.MAX_FILE_SIZE:
            raise ValueError(
                "檔案超過 1 GiB 上限"
            )

    # --------------------------------------------------
    # 寫入文字
    # --------------------------------------------------

    def write_text(self, relative_path, content):

        if not isinstance(content, str):
            raise TypeError("內容必須是文字")

        encoded = content.encode("utf-8")

        self.check_size(len(encoded))

        target = self.validate_path(relative_path)

        self.check_sandbox_permission(target)

        if target.exists() and not target.is_file():
            raise PermissionError(
                "目標不是一般檔案"
            )

        self._ensure_parent_directories(target)

        self.check_file_limit(target)

        with target.open("w", encoding="utf-8") as file:
            file.write(content)

        return True

    # --------------------------------------------------
    # 寫入二進位
    # --------------------------------------------------

    def write_bytes(self, relative_path, content):

        if not isinstance(content, bytes):
            raise TypeError("內容必須是 bytes")

        self.check_size(len(content))

        target = self.validate_path(relative_path)

        relative = target.relative_to(self.base_dir)

        if relative.parts[0] != "sandbox":
            raise PermissionError(
                "二進位檔只能在 sandbox/ 建立"
            )

        self._ensure_parent_directories(target)

        if target.exists() and not target.is_file():
            raise PermissionError(
                "目標不是一般檔案"
            )

        self.check_file_limit(target)

        with target.open("wb") as file:
            file.write(content)

        return True

    # --------------------------------------------------
    # 刪除檔案
    # --------------------------------------------------

    def delete_file(self, relative_path):

        target = self.validate_path(relative_path)

        relative = target.relative_to(self.base_dir)

        if relative.parts[0] in {"data", "logs"}:
            raise PermissionError(
                "禁止自動刪除系統資料或日誌"
            )

        if target.exists() and target.is_file():
            target.unlink()
            return True

        return False

    # --------------------------------------------------
    # 禁止操作
    # --------------------------------------------------

    def check_operation(self, operation):

        if operation in self.FORBIDDEN_OPERATIONS:
            raise PermissionError(
                f"GPA 安全政策禁止：{operation}"
            )

        return True

    # --------------------------------------------------
    # Sandbox 執行政策
    # --------------------------------------------------

    def sandbox_execution_policy(self):

        return {
            "enabled": True,
            "execution_method": "isolated_container",
            "network": False,
            "secrets_access": False,
            "repository_access": False,
            "host_mounts": False,
            "privileged": False,
            "memory_limit": "256m",
            "cpu_limit": "0.5",
            "timeout_seconds": 30
        }

    # --------------------------------------------------
    # 安全狀態
    # --------------------------------------------------

    def status(self):

        return {
            "version": self.VERSION,
            "max_file_size_bytes": self.MAX_FILE_SIZE,
            "max_files_per_run": self.MAX_FILES_PER_RUN,
            "created_files": self.created_files,
            "max_directories_per_run": self.MAX_DIRECTORIES_PER_RUN,
            "created_directories": self.created_directories,
            "python_creation": "sandbox_only",
            "yaml_creation": "sandbox_only",
            "binary_creation": "sandbox_only",
            "directory_creation": True,
            "nested_directories": True,
            "secrets_access": False,
            "path_traversal": False,
            "sandbox_execution": True
        }
