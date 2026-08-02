import os
import re
from typing import List, Dict, Any
from agent.tools.file_ops import FileOps

class SearchOps:
    """Tooling to search codebase for symbols, routes, schemas, and usage patterns."""

    @staticmethod
    def search_pattern(root_dir: str, pattern: str, ignore_dirs: List[str] = None) -> List[Dict[str, Any]]:
        compiled = re.compile(pattern, re.IGNORECASE)
        matches = []
        files = FileOps.list_files_recursive(root_dir, ignore_dirs=ignore_dirs)

        for rel_file in files:
            full_path = os.path.join(root_dir, rel_file)
            try:
                content = FileOps.read_file(full_path)
                for line_idx, line in enumerate(content.splitlines(), start=1):
                    if compiled.search(line):
                        matches.append({
                            "file": rel_file,
                            "line": line_idx,
                            "content": line.strip()
                        })
            except Exception:
                continue
        return matches

    @staticmethod
    def find_mongoose_models(root_dir: str) -> List[str]:
        """Identifies files containing Mongoose model definitions."""
        matches = SearchOps.search_pattern(root_dir, r"mongoose\.model\(")
        return list({m["file"] for m in matches})

    @staticmethod
    def find_express_routes(root_dir: str) -> List[str]:
        """Identifies files containing Express route declarations."""
        matches = SearchOps.search_pattern(root_dir, r"app\.(get|post|put|delete|use|patch)\(")
        return list({m["file"] for m in matches})

    @staticmethod
    def find_controllers(root_dir: str) -> List[str]:
        """Identifies controller files by exports and function handlers."""
        matches = SearchOps.search_pattern(root_dir, r"exports\.\w+\s*=")
        return list({m["file"] for m in matches})
