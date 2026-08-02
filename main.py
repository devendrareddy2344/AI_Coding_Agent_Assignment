import os
import sys
import argparse
import logging
from dotenv import load_dotenv
from agent.config import AgentConfig
from agent.core.explorer import RepoExplorer
from agent.core.planner import ExecutionPlanner
from agent.core.executor import CodeExecutor
from agent.core.verifier import CodeVerifier
from agent.core.reporter import AgentReporter
from agent.core.llm_client import LLMClient
from agent.tools.file_ops import FileOps

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
        datefmt="%H:%M:%S"
    )

def main():
    # Load environment variables from .env file
    load_dotenv()
    
    setup_logging()
    logger = logging.getLogger("AtlasAgent")

    parser = argparse.ArgumentParser(description="Atlas Autonomous AI Coding Agent")
    parser.add_argument("--target-repo", type=str, default="./target_repo", help="Path to target repository")
    parser.add_argument("--prompt", type=str, default="Enhance the app architecture, add validation and better error handling, and improve note search and organization.", help="Product requirement prompt")
    parser.add_argument("--provider", type=str, default="gemini", help="LLM provider (gemini, openai, anthropic, openrouter, or rule_engine)")
    parser.add_argument("--model", type=str, default=None, help="Custom model name (for openrouter or other providers that support model selection)")
    parser.add_argument("--report-out", type=str, default="agent_execution_report.md", help="Output path for final execution report")

    args = parser.parse_args()

    print("=" * 80)
    print("ATLAS AUTONOMOUS AI CODING AGENT")
    print("=" * 80)
    print(f"Target Repository: {args.target_repo}")
    print(f"User Request     : {args.prompt}")
    print(f"LLM Provider     : {args.provider}")
    print("=" * 80)

    # 1. Initialize LLM Client & Explorer
    llm_client = LLMClient(provider=args.provider, model=args.model)
    try:
        target_repo = FileOps.validate_repo_path(args.target_repo)
    except Exception as e:
        logger.error(f"Invalid target repository: {e}")
        print(f"[ERROR] Invalid target repository: {e}")
        sys.exit(1)

    explorer = RepoExplorer(target_repo=target_repo)

    # 2. Step 1: Autonomous Repository Exploration
    logger.info("PHASE 1: Exploring Repository Structure...")
    repo_map = explorer.explore()
    print(f"[OK] Explored {len(repo_map.files)} files. Tech Stack: {repo_map.framework}")

    # 3. Step 2: Formulate Execution Plan
    logger.info("PHASE 2: Formulating Execution Plan...")
    planner = ExecutionPlanner(llm_client=llm_client)
    plan = planner.create_plan(repo_map=repo_map, user_request=args.prompt)
    print(f"[OK] Created Execution Plan with {len(plan.tasks)} task(s):")
    for t in plan.tasks:
        print(f"  - [{t.action_type}] {t.id}: {t.title} -> {t.target_file}")

    # 4. Step 3: Execute Modifications
    logger.info("PHASE 3: Modifying Codebase...")
    executor = CodeExecutor(target_repo=target_repo, llm_client=llm_client)
    completed_tasks = executor.execute_plan(plan=plan)

    # 5. Step 4: Verify Functionality
    logger.info("PHASE 4: Verifying Application Functionality...")
    verifier = CodeVerifier(target_repo=target_repo)
    verification_results = verifier.verify()
    print(f"[OK] Verification Status: {'PASSED' if verification_results.passed else 'WARNINGS DETECTED'}")

    # 6. Step 5: Generate Comprehensive Summary & Report
    logger.info("PHASE 5: Generating Executive Summary & Report...")
    report_md = AgentReporter.generate_report(
        user_request=args.prompt,
        repo_map=repo_map,
        plan=plan,
        modified_files=executor.modified_files,
        verification=verification_results
    )

    with open(args.report_out, "w", encoding="utf-8") as f:
        f.write(report_md)

    print("=" * 80)
    print(f"EXECUTION COMPLETE! Report written to: {args.report_out}")
    print("=" * 80)
    print(report_md)

if __name__ == "__main__":
    main()
