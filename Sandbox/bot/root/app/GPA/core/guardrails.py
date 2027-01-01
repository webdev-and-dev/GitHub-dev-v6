
# -*- coding: utf-8 -*-

"""
GPA Guardrails
全球警察總局安全監督系統
"""

from pathlib import Path


class Guardrails:

    MAX_FILE_SIZE = 200 * 1024
    MAX_FILES_PER_RUN = 20

    ALLOWED_DIRECTORIES = {
        "bulletins",
        "departments",
        "reports",
        "logs",
        "data"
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
            raise RuntimeError(
                "GPA 根目錄不存在"
            )

        required = [
            "core",
            "config",
            "data",
            "logs"
        ]

        for directory in required:

            path = self.base_dir / directory

            if not path.exists():
                raise RuntimeError(
                    f"缺少必要資料夾：{directory}"
                )

            if not path.is_dir():
                raise RuntimeError(
                    f"必要路徑不是資料夾：{directory}"
                )

        return True

    # --------------------------------------------------------
    # 路徑安全檢查
    # --------------------------------------------------------

    def validate_path(self, relative_path):

        candidate = Path(relative_path)

        if candidate.is_absolute():
            raise PermissionError(
                "禁止使用絕對路徑"
            )

        if ".." in candidate.parts:
            raise PermissionError(
                "禁止路徑穿越"
            )

        if not candidate.parts:
            raise PermissionError(
                "檔案路徑不可為空"
            )

        if candidate.parts[0] not in self.ALLOWED_DIRECTORIES:
            raise PermissionError(
                "不允許寫入此目錄"
            )

        if candidate.name in self.FORBIDDEN_NAMES:
            raise PermissionError(
                "禁止建立敏感檔案"
            )

        resolved = (
            self.base_dir / candidate
        ).resolve()

        try:
            resolved.relative_to(self.base_dir)
        except ValueError:
            raise PermissionError(
                "檔案位置超出 GPA 根目錄"
            )

        if resolved.is_symlink():
            raise PermissionError(
                "禁止透過符號連結寫入"
            )

        return resolved

    # --------------------------------------------------------
    # 寫入檔案
    # --------------------------------------------------------

    def write_text(self, relative_path, content):

        if not isinstance(content, str):
            raise TypeError(
                "只允許寫入文字內容"
            )

        if len(content.encode("utf-8")) > self.MAX_FILE_SIZE:
            raise ValueError(
                "檔案超過 200 KB 上限"
            )

        target = self.validate_path(relative_path)

        if target.suffix.lower() in {
            ".py",
            ".yml",
            ".yaml",
            ".sh",
            ".exe",
            ".dll",
            ".so",
            ".bin"
        }:
            raise PermissionError(
                "禁止自動建立程式碼、工作流程或二進位檔"
            )

        if not target.exists():
            if self.created_files >= self.MAX_FILES_PER_RUN:
                raise PermissionError(
                    "本次執行已達檔案建立上限"
                )

            self.created_files += 1

        target.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with target.open(
            "w",
            encoding="utf-8"
        ) as file:

            file.write(content)

        return True

    # --------------------------------------------------------
    # 檔案刪除
    # --------------------------------------------------------

    def delete_file(self, relative_path):

        target = self.validate_path(relative_path)

        if target.suffix.lower() in {
            ".json",
            ".log"
        }:
            raise PermissionError(
                "禁止自動刪除系統資料或日誌"
            )

        if target.exists() and target.is_file():
            target.unlink()
            return True

        return False

    # --------------------------------------------------------
    # 安全資訊
    # --------------------------------------------------------

    def status(self):

        return {
            "system": "GPA Guardrails",
            "max_file_size": self.MAX_FILE_SIZE,
            "max_files_per_run": self.MAX_FILES_PER_RUN,
            "created_files": self.created_files,
            "allowed_directories": sorted(
                self.ALLOWED_DIRECTORIES
            ),
            "workflow_modification": False,
            "binary_file_creation": False,
            "ai_code_execution": False
        }
