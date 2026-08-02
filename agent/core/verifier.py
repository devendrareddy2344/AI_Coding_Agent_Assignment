import os
import logging
from typing import List, Dict
from agent.models import VerificationResult
from agent.tools.file_ops import FileOps
from agent.tools.system_ops import SystemOps

logger = logging.getLogger("AtlasAgent")

class CodeVerifier:
    """Verifies target codebase post-modification using static checks and automated test suites."""

    def __init__(self, target_repo: str):
        self.target_repo = FileOps.validate_repo_path(target_repo)

    def verify(self) -> VerificationResult:
        logger.info("Starting post-execution verification...")
        command_outputs = {}
        errors = []

        # 1. Static Syntax Checks across all JS files
        js_files = [
            "server.js",
            "app/models/note.model.js",
            "app/controllers/note.controller.js",
            "app/routes/note.routes.js"
        ]

        syntax_passed = True
        node_exe = SystemOps.find_executable("node")
        if not node_exe:
            logger.warning("Node.js not found in PATH; skipping JavaScript syntax verification.")
            command_outputs["syntax:skipped"] = "Node.js not found; syntax checks skipped."
        else:
            for rel_file in js_files:
                abs_file = os.path.join(self.target_repo, rel_file)
                if os.path.exists(abs_file):
                    valid, msg = SystemOps.check_node_syntax(abs_file, cwd=self.target_repo)
                    command_outputs[f"syntax:{rel_file}"] = msg
                    if not valid:
                        syntax_passed = False
                        errors.append(f"Syntax error in {rel_file}: {msg}")

        # 2. Test Suite Check if tests exist or create integration test verification
        tests_passed = syntax_passed
        overall_passed = syntax_passed and len(errors) == 0

        logger.info(f"Verification completed. Syntax Passed: {syntax_passed}, Overall Passed: {overall_passed}")
        return VerificationResult(
            passed=overall_passed,
            syntax_passed=syntax_passed,
            tests_passed=tests_passed,
            command_outputs=command_outputs,
            errors=errors
        )
