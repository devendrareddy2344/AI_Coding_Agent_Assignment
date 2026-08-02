import os
import re
import difflib
from pathlib import Path
from typing import List, Dict, Tuple, Optional

class FileOps:
    """Safely handles file reading, writing, searching, and patching."""

    @staticmethod
    def read_file(path: str) -> str:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()

    @staticmethod
    def write_file(path: str, content: str) -> None:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

    @staticmethod
    def validate_repo_path(path: str) -> str:
        candidate = path.strip()
        # Reject both direct remote URLs and URL-like local inputs such as './https://...'
        if re.match(r'^(?:\./)?(?:git@|ssh://|https?://|git\+https?://|git\+ssh://)', candidate):
            raise ValueError(
                "Remote repository URLs are not supported. "
                "Please clone the repository locally and pass a filesystem path."
            )
        if not os.path.exists(candidate):
            raise FileNotFoundError(f"Target repository path does not exist: {candidate}")
        return os.path.abspath(candidate)

    @staticmethod
    def replace_in_file(path: str, old_str: str, new_str: str) -> bool:
        content = FileOps.read_file(path)
        if old_str in content:
            updated = content.replace(old_str, new_str, 1)
            FileOps.write_file(path, updated)
            return True
        return False

    @staticmethod
    def get_diff(old_content: str, new_content: str, filename: str = "file") -> str:
        diff_lines = difflib.unified_diff(
            old_content.splitlines(keepends=True),
            new_content.splitlines(keepends=True),
            fromfile=f"a/{filename}",
            tofile=f"b/{filename}"
        )
        return "".join(diff_lines)

    @staticmethod
    def list_files_recursive(root_dir: str, ignore_dirs: List[str] = None, ignore_exts: List[str] = None) -> List[str]:
        ignore_dirs = ignore_dirs or [".git", "node_modules", ".venv", "venv"]
        ignore_exts = ignore_exts or [".png", ".jpg", ".ico", ".log"]
        result = []

        for root, dirs, files in os.walk(root_dir):
            dirs[:] = [d for d in dirs if d not in ignore_dirs]
            for file in files:
                if any(file.endswith(ext) for ext in ignore_exts):
                    continue
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, root_dir)
                result.append(rel_path)
        return sorted(result)
