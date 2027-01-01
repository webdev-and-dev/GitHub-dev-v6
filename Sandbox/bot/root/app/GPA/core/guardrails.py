
# -*- coding: utf-8 -*-

"""
GPA Guardrails v2
全球警察總局安全監督系統

新規格：
- 單檔最大 1 GiB
- 每次最多建立 100 個檔案
- Python / YAML / Binary 僅限 sandbox/
- 禁止修改 Secrets
- 禁止路徑穿越
"""

from pathlib import Path


class Guardrails:

    MAX_FILE_SIZE = 1024 * 1024 * 1024
    MAX_FILES_PER_RUN = 100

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
        ".yaml"
    }

    FORBIDDEN_NAMES = {
        ".env",
        "credentials.json",
        "secrets.json",
        "token.txt"
    }

    def __init__(self, base_dir, config):

        self.base_dir = Path(base_dir).resolve()
        self.config = config
        self.created_files = 0

    # --------------------------------------------------------
    # 環境檢查
    # --------------------------------------------------------

    def verify_environment(self):

        if not self.base_dir.exists():
            raise RuntimeError("GPA 根目錄不存在")

        required = [
            "core",
            "config",
            "data",
            "logs"
        ]

        for directory in required:

            path = self.base_dir / directory

            if not path.exists() or not path.is_dir():
                raise RuntimeError(
                    f"缺少必要資料夾：{directory}"
                )

        return True

    # --------------------------------------------------------
    # 路徑安全檢查
    # --------------------------------------------------------

    def validate_path(self, relative_path):

        candidate = Path(relative_path)

        if candidate.is_absolute():
            raise PermissionError("禁止使用絕對路徑")

        if not candidate.parts or ".." in candidate.parts:
            raise PermissionError("禁止空路徑或路徑穿越")

        if candidate.parts[0] not in self.ALLOWED_DIRECTORIES:
            raise PermissionError("不允許寫入此目錄")

        if candidate.name in self.FORBIDDEN_NAMES:
            raise PermissionError("禁止建立敏感檔案")

        # 檢查路徑上的既有符號連結
        current = self.base_dir

        for part in candidate.parts:
            current = current / part

            if current.is_symlink():
                raise PermissionError("禁止透過符號連結存取檔案")

        resolved = (self.base_dir / candidate).resolve()

        try:
            resolved.relative_to(self.base_dir)
        except ValueError:
            raise PermissionError("檔案位置超出 GPA 根目錄")

        return resolved

    # --------------------------------------------------------
    # 檔案建立數量
    # --------------------------------------------------------

    def check_file_limit(self, target):

        if not target.exists():
            if self.created_files >= self.MAX_FILES_PER_RUN:
                raise PermissionError(
                    "本次執行已達 100 個新檔案上限"
                )

            self.created_files += 1

    # --------------------------------------------------------
    # Sandbox 權限檢查
    # --------------------------------------------------------

    def check_sandbox_permission(self, target):

        try:
            relative = target.relative_to(self.base_dir)
        except ValueError:
            raise PermissionError("路徑不在 GPA 根目錄")

        if not relative.parts:
            raise PermissionError("無效檔案路徑")

        extension = target.suffix.lower()

        if extension in self.SANDBOX_ONLY_EXTENSIONS:
            if relative.parts[0] != "sandbox":
                raise PermissionError(
                    "Python 和 YAML 只能在 sandbox/ 建立"
                )

    # --------------------------------------------------------
    # 檔案大小檢查
    # --------------------------------------------------------

    def check_size(self, size):

        if size > self.MAX_FILE_SIZE:
            raise ValueError(
                "檔案超過 1 GiB 上限"
            )

    # --------------------------------------------------------
    # 寫入文字檔
    # --------------------------------------------------------

    def write_text(self, relative_path, content):

        if not isinstance(content, str):
            raise TypeError("文字檔內容必須是字串")

        encoded = content.encode("utf-8")

        self.check_size(len(encoded))

        target = self.validate_path(relative_path)

        self.check_sandbox_permission(target)

        if target.exists() and not target.is_file():
            raise PermissionError("目標不是一般檔案")

        self.check_file_limit(target)

        target.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with target.open("w", encoding="utf-8") as file:
            file.write(content)

        return True

    # --------------------------------------------------------
    # 寫入二進位檔
    # --------------------------------------------------------

    def write_bytes(self, relative_path, content):

        if not isinstance(content, bytes):
            raise TypeError("二進位內容必須是 bytes")

        target = self.validate_path(relative_path)

        relative = target.relative_to(self.base_dir)

        if relative.parts[0] != "sandbox":
            raise PermissionError(
                "二進位檔只能在 sandbox/ 建立"
            )

        self.check_size(len(content))

        if target.exists() and not target.is_file():
            raise PermissionError("目標不是一般檔案")

        self.check_file_limit(target)

        target.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with target.open("wb") as file:
            file.write(content)

        return True

    # --------------------------------------------------------
    # 刪除檔案
    # --------------------------------------------------------

    def delete_file(self, relative_path):

        target = self.validate_path(relative_path)

        relative = target.relative_to(self.base_dir)

        if relative.parts[0] in {"data", "logs"}:
            raise PermissionError(
                "禁止自動刪除系統資料及日誌"
            )

        if target.exists() and target.is_file():
            target.unlink()
            return True

        return False

    # --------------------------------------------------------
    # 安全狀態
    # --------------------------------------------------------

    def status(self):

        return {
            "system": "GPA Guardrails v2",
            "max_file_size_bytes": self.MAX_FILE_SIZE,
            "max_files_per_run": self.MAX_FILES_PER_RUN,
            "created_files": self.created_files,
            "python_creation": "sandbox_only",
            "yaml_creation": "sandbox_only",
            "binary_creation": "sandbox_only",
            "secrets_modification": False,
            "path_traversal": False,
            "allowed_directories": sorted(
                self.ALLOWED_DIRECTORIES
            )
        }
