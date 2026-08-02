import os
import shutil
import subprocess
from typing import Tuple, Optional

class SystemOps:
    """Handles execution of terminal commands, node syntax checks, and testing suites."""

    @staticmethod
    def find_executable(name: str) -> Optional[str]:
        # Try standard PATH search
        exe = shutil.which(name)
        if exe:
            return exe
        
        # Windows-specific search fallbacks
        common_paths = [
            f"C:\\Program Files\\nodejs\\{name}.exe",
            f"C:\\Program Files (x86)\\nodejs\\{name}.exe",
            f"C:\\nvm4w\\nodejs\\{name}.exe",
            os.path.expanduser(f"~\\AppData\\Local\\ms-playwright-go\\1.57.0\\node.exe"),
            os.path.expanduser(f"~\\AppData\\Roaming\\npm\\{name}.cmd"),
            os.path.expanduser(f"~\\AppData\\Local\\Programs\\Python\\Python311\\{name}.exe"),
            os.path.expanduser(f"~\\AppData\\Local\\Programs\\Python\\Python312\\{name}.exe")
        ]
        for path in common_paths:
            if os.path.exists(path):
                return path
        return None

    @staticmethod
    def run_command(command: str, cwd: str, timeout: int = 30) -> Tuple[int, str, str]:
        """Runs a shell command and returns (exit_code, stdout, stderr)."""
        try:
            process = subprocess.Popen(
                command,
                shell=True,
                cwd=cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace"
            )
            stdout, stderr = process.communicate(timeout=timeout)
            return process.returncode, stdout, stderr
        except subprocess.TimeoutExpired:
            process.kill()
            return -1, "", f"Command '{command}' timed out after {timeout} seconds."
        except Exception as e:
            return -1, "", str(e)

    @staticmethod
    def check_node_syntax(file_path: str, cwd: str) -> Tuple[bool, str]:
        """Runs 'node --check <file_path>' to verify JS syntax."""
        node_bin = SystemOps.find_executable("node") or "node"
        code, out, err = SystemOps.run_command(f'"{node_bin}" --check "{file_path}"', cwd=cwd)
        if code == 0:
            return True, "Syntax valid"
        return False, err or out
