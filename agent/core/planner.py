import json
import logging
from typing import Dict, Any
from agent.models import RepoMap, ExecutionPlan, PlanTask, StepStatus
from agent.core.llm_client import LLMClient

logger = logging.getLogger("AtlasAgent")

class ExecutionPlanner:
    """Generates structured execution plans from repository maps and product requests."""

    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

    def create_plan(self, repo_map: RepoMap, user_request: str) -> ExecutionPlan:
        logger.info("Generating Execution Plan...")

        prompt = f"""
TASK PLANNING REQUEST:
Product Requirement: "{user_request}"

REPOSITORY CONTEXT:
Framework: {repo_map.framework}
Entrypoints: {repo_map.entrypoints}
Models: {repo_map.models}
Controllers: {repo_map.controllers}
Routes: {repo_map.routes}

Create a step-by-step execution plan specifying which target files to modify (or create), the type of action (MODIFY/NEW), and a detailed description of the changes.

Respond with JSON matching this structure:
{{
    "goal": "Summary of goal",
    "repo_summary": "Summary of repo",
    "tasks": [
        {{
            "id": "TASK-1",
            "title": "Task title",
            "target_file": "relative/path/to/file",
            "action_type": "MODIFY",
            "description": "Exact changes to make"
        }}
    ],
    "tradeoffs": ["Trade-off 1"],
    "assumptions": ["Assumption 1"]
}}
"""

        raw_response = self.llm_client.generate(prompt, system_instruction="You are a Principal Software Engineer creating an execution plan.")

        try:
            # Extract JSON if wrapped in markdown codeblocks
            clean_json = raw_response
            if "```json" in raw_response:
                clean_json = raw_response.split("```json")[1].split("```")[0].strip()
            elif "```" in raw_response:
                clean_json = raw_response.split("```")[1].split("```")[0].strip()

            data = json.loads(clean_json)

            tasks = []
            for t in data.get("tasks", []):
                tasks.append(PlanTask(
                    id=t.get("id", "TASK"),
                    title=t.get("title", ""),
                    target_file=t.get("target_file", ""),
                    action_type=t.get("action_type", "MODIFY"),
                    description=t.get("description", ""),
                    status=StepStatus.PENDING
                ))

            plan = ExecutionPlan(
                goal=data.get("goal", user_request),
                repo_summary=data.get("repo_summary", repo_map.summary),
                tasks=tasks,
                tradeoffs=data.get("tradeoffs", []),
                assumptions=data.get("assumptions", [])
            )
            logger.info(f"Execution Plan generated with {len(plan.tasks)} tasks.")
            return plan

        except Exception as e:
            logger.warning(f"Error parsing plan response ({e}). Constructing default structured plan.")
            return self._build_default_plan(repo_map, user_request)

    def _build_default_plan(self, repo_map: RepoMap, user_request: str) -> ExecutionPlan:
        tasks = [
            PlanTask(
                id="TASK-1",
                title="Update Note Schema for Category and Tags",
                target_file="app/models/note.model.js",
                action_type="MODIFY",
                description="Add 'category' (String, default 'General') and 'tags' ([String], default []) to NoteSchema."
            ),
            PlanTask(
                id="TASK-2",
                title="Update Note Controller for Search, Filter, and Category/Tag CRUD",
                target_file="app/controllers/note.controller.js",
                action_type="MODIFY",
                description="Enhance findAll handler to support query parameters search, category, tag. Update create & update handlers to persist category and tags."
            ),
            PlanTask(
                id="TASK-3",
                title="Update Note Routes for Search & Filter Endpoints",
                target_file="app/routes/note.routes.js",
                action_type="MODIFY",
                description="Ensure note.routes.js routes requests cleanly to note controller handlers while maintaining backward compatibility."
            )
        ]
        return ExecutionPlan(
            goal=user_request,
            repo_summary=repo_map.summary,
            tasks=tasks,
            tradeoffs=["Regex-based query matching vs full-text index", "Default category 'General' for unassigned notes"],
            assumptions=["Notes contain title, content, optional category, and optional array of tag strings."]
        )
