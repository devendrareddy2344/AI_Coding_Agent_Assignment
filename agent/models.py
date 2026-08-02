from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum

class StepStatus(Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"

@dataclass
class FileMetadata:
    rel_path: str
    abs_path: str
    extension: str
    size_bytes: int
    purpose: str = ""
    dependencies: List[str] = field(default_factory=list)

@dataclass
class RepoMap:
    root_path: str
    framework: str
    main_language: str
    entrypoints: List[str]
    models: List[str]
    controllers: List[str]
    routes: List[str]
    files: List[FileMetadata]
    dependency_graph: Dict[str, List[str]] = field(default_factory=dict)
    summary: str = ""

@dataclass
class PlanTask:
    id: str
    title: str
    description: str
    target_file: str
    action_type: str  # MODIFY, NEW, DELETE
    status: StepStatus = StepStatus.PENDING
    error_message: Optional[str] = None
    diff: Optional[str] = None

@dataclass
class ExecutionPlan:
    goal: str
    repo_summary: str
    tasks: List[PlanTask]
    tradeoffs: List[str] = field(default_factory=list)
    assumptions: List[str] = field(default_factory=list)

@dataclass
class VerificationResult:
    passed: bool
    syntax_passed: bool
    tests_passed: bool
    command_outputs: Dict[str, str] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)

@dataclass
class AgentReport:
    repo_analysis: str
    architecture_overview: str
    user_request: str
    plan: ExecutionPlan
    modified_files: List[str]
    verification: VerificationResult
    security_review: str
    performance_review: str
    documentation: str
    remaining_risks: List[str]
    future_improvements: List[str]
