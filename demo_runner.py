"""
Demo Runner for Atlas AI Coding Agent
Demonstrates end-to-end execution of the agent on target_repo (node-easy-notes-app).
"""

import os
import sys
import logging
from agent.core.explorer import RepoExplorer
from agent.core.planner import ExecutionPlanner
from agent.core.executor import CodeExecutor
from agent.core.verifier import CodeVerifier
from agent.core.reporter import AgentReporter
from agent.core.llm_client import LLMClient

def run_demo():
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    logger = logging.getLogger("DemoRunner")

    target_repo = os.path.abspath("./target_repo")
    user_request = "Enhance the app architecture, add validation and better error handling, and improve note search and organization."

    print("=" * 80)
    print("STARTING ATLAS AI CODING AGENT DEMONSTRATION RUN")
    print("=" * 80)
    print(f"Target Repo: {target_repo}")
    print(f"Prompt: {user_request}\n")

    # Step 1: LLM Client & Explorer
    llm_client = LLMClient(provider="rule_engine")  # Using rule_engine for demo
    explorer = RepoExplorer(target_repo=target_repo)

    logger.info("Stage 1: Autonomous Repository Exploration")
    repo_map = explorer.explore()
    print(f"  └─ Discovered {len(repo_map.files)} source files. Detected Framework: {repo_map.framework}")

    # Step 2: Planning
    logger.info("Stage 2: Execution Planning")
    planner = ExecutionPlanner(llm_client=llm_client)
    plan = planner.create_plan(repo_map=repo_map, user_request=user_request)
    print(f"  └─ Created Execution Plan with {len(plan.tasks)} task(s):")
    for t in plan.tasks:
        print(f"      • [{t.action_type}] {t.id}: {t.title}")

    # Step 3: Execution
    logger.info("Stage 3: Code Modification & Transformation")
    executor = CodeExecutor(target_repo=target_repo, llm_client=llm_client)
    completed_tasks = executor.execute_plan(plan=plan)
    print(f"  └─ Modified Files: {', '.join(executor.modified_files)}")

    # Step 4: Verification
    logger.info("Stage 4: Post-execution Verification & Syntax Check")
    verifier = CodeVerifier(target_repo=target_repo)
    verification = verifier.verify()
    print(f"  - Syntax Validation: {'PASSED' if verification.syntax_passed else 'FAILED'}")

    # Step 5: Executive Summary
    logger.info("Stage 5: Report & Summary Generation")
    report = AgentReporter.generate_report(
        user_request=user_request,
        repo_map=repo_map,
        plan=plan,
        modified_files=executor.modified_files,
        verification=verification
    )

    report_file = os.path.join(".", "agent_execution_report.md")
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(report)

    print("\n" + "=" * 80)
    print(f"DEMONSTRATION COMPLETE! Report saved to {report_file}")
    print("=" * 80)
    print("\nSUMMARY HIGHLIGHTS:")
    print(report[:800] + "\n...\n")

if __name__ == "__main__":
    run_demo()
