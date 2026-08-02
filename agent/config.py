import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, List

@dataclass
class AgentConfig:
    target_repo_path: Path = Path("./target_repo")
    max_exploration_depth: int = 4
    ignored_directories: List[str] = field(default_factory=lambda: [
        ".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".idea", ".vscode"
    ])
    ignored_extensions: List[str] = field(default_factory=lambda: [
        ".png", ".jpg", ".jpeg", ".ico", ".svg", ".lock", ".log", ".pyc"
    ])
    llm_provider: str = os.getenv("LLM_PROVIDER", "gemini")  # gemini, openai, anthropic, or rule_engine
    llm_model: str = os.getenv("LLM_MODEL", "gemini-2.5-flash")
    api_key: Optional[str] = os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
    syntax_checker_cmd: str = "node --check"
    test_suite_cmd: str = "npm test"
