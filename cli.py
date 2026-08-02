"""
Atlas AI Coding Agent - Unified CLI Interface
Provides a single command-line interface for all agent operations.
"""

import os
import sys
import argparse
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from agent.config import AgentConfig
from agent.core.explorer import RepoExplorer
from agent.core.planner import ExecutionPlanner
from agent.core.executor import CodeExecutor
from agent.core.verifier import CodeVerifier
from agent.core.reporter import AgentReporter
from agent.core.llm_client import LLMClient
from agent.tools.file_ops import FileOps

def setup_logging(verbose=False):
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
        datefmt="%H:%M:%S"
    )

def run_agent(args):
    """Run the autonomous agent on a target repository."""
    logger = logging.getLogger("AtlasAgent")
    
    print("=" * 80)
    print("ATLAS AUTONOMOUS AI CODING AGENT")
    print("=" * 80)
    print(f"Target Repository: {args.target_repo}")
    print(f"User Request     : {args.prompt}")
    print(f"LLM Provider     : {args.provider}")
    if args.model:
        print(f"LLM Model        : {args.model}")
    print("=" * 80)

    # Initialize LLM Client & Explorer
    llm_client = LLMClient(provider=args.provider, model=args.model)
    try:
        target_repo = FileOps.validate_repo_path(args.target_repo)
    except Exception as e:
        logger.error(f"Invalid target repository: {e}")
        print(f"[ERROR] Invalid target repository: {e}")
        sys.exit(1)

    explorer = RepoExplorer(target_repo=target_repo)

    # Phase 1: Autonomous Repository Exploration
    logger.info("PHASE 1: Exploring Repository Structure...")
    repo_map = explorer.explore()
    print(f"[OK] Explored {len(repo_map.files)} files. Tech Stack: {repo_map.framework}")

    # Phase 2: Formulate Execution Plan
    logger.info("PHASE 2: Formulating Execution Plan...")
    planner = ExecutionPlanner(llm_client=llm_client)
    plan = planner.create_plan(repo_map=repo_map, user_request=args.prompt)
    print(f"[OK] Created Execution Plan with {len(plan.tasks)} task(s):")
    for t in plan.tasks:
        print(f"  - [{t.action_type}] {t.id}: {t.title} -> {t.target_file}")

    # Phase 3: Execute Modifications
    logger.info("PHASE 3: Modifying Codebase...")
    executor = CodeExecutor(target_repo=target_repo, llm_client=llm_client)
    completed_tasks = executor.execute_plan(plan=plan)

    # Phase 4: Verify Functionality
    logger.info("PHASE 4: Verifying Application Functionality...")
    verifier = CodeVerifier(target_repo=target_repo)
    verification_results = verifier.verify()
    print(f"[OK] Verification Status: {'PASSED' if verification_results.passed else 'WARNINGS DETECTED'}")

    # Phase 5: Generate Comprehensive Summary & Report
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

def explore_repo(args):
    """Explore and analyze a repository without making changes."""
    print("=" * 80)
    print("REPOSITORY EXPLORATION MODE")
    print("=" * 80)
    print(f"Target Repository: {args.target_repo}")
    print("=" * 80)

    try:
        target_repo = FileOps.validate_repo_path(args.target_repo)
    except Exception as e:
        print(f"[ERROR] Invalid target repository: {e}")
        sys.exit(1)

    explorer = RepoExplorer(target_repo=target_repo)
    repo_map = explorer.explore()

    print(f"\nFramework: {repo_map.framework}")
    print(f"Language: {repo_map.main_language}")
    print(f"Entrypoints: {', '.join(repo_map.entrypoints)}")
    print(f"\nFiles Found: {len(repo_map.files)}")
    print(f"Models: {len(repo_map.models)}")
    print(f"Controllers: {len(repo_map.controllers)}")
    print(f"Routes: {len(repo_map.routes)}")

    print(f"\nModel Files:")
    for model in repo_map.models:
        print(f"  - {model}")

    print(f"\nController Files:")
    for controller in repo_map.controllers:
        print(f"  - {controller}")

    print(f"\nRoute Files:")
    for route in repo_map.routes:
        print(f"  - {route}")

    print("=" * 80)

def test_llm(args):
    """Test LLM integration and fallback reasoning."""
    print("=" * 80)
    print("LLM INTEGRATION TEST")
    print("=" * 80)
    print(f"Provider: {args.provider}")
    if args.model:
        print(f"Model: {args.model}")
    print("=" * 80)

    client = LLMClient(provider=args.provider, model=args.model)
    test_prompt = "PLANNING: Enhance the app architecture, add validation and better error handling, and improve note search and organization."

    print(f"\nSending test prompt: {test_prompt[:60]}...")
    
    try:
        response = client.generate(
            prompt=test_prompt,
            system_instruction="You are a Principal AI Agent that creates structured execution plans."
        )
        
        print("\n--- LLM RESPONSE ---")
        print(response)
        print("---------------------")
        
        if response and len(response) > 100:
            print(f"\n[OK] Test successful! Response length: {len(response)} characters")
        else:
            print("\n[WARN] Response received but seems incomplete")
            
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        print("Falling back to heuristic reasoning...")

def run_tests(args):
    """Run the agent test suite."""
    import subprocess
    print("=" * 80)
    print("RUNNING AGENT TEST SUITE")
    print("=" * 80)
    
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
        cwd=os.getcwd()
    )
    
    return result.returncode

def main():
    parser = argparse.ArgumentParser(
        description="Atlas AI Coding Agent - Autonomous Software Engineering Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run agent on repository
  python cli.py run --target-repo ./target_repo --prompt "Enhance the app architecture, add validation and better error handling, and improve note search and organization."
  
  # Explore repository without changes
  python cli.py explore --target-repo ./target_repo
  
  # Test LLM integration
  python cli.py test-llm --provider openrouter
  
  # Run test suite
  python cli.py test
        """
    )

    # Global arguments
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")

    # Subcommands
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Run command
    run_parser = subparsers.add_parser("run", help="Run the autonomous agent")
    run_parser.add_argument("--target-repo", type=str, default="./target_repo", 
                          help="Path to target repository")
    run_parser.add_argument("--prompt", type=str, 
                          default="Enhance the app architecture, add validation and better error handling, and improve note search and organization.",
                          help="Product requirement prompt")
    run_parser.add_argument("--provider", type=str, 
                          default=os.getenv("DEFAULT_LLM_PROVIDER", "rule_engine"),
                          help="LLM provider (gemini, openai, anthropic, openrouter, rule_engine)")
    run_parser.add_argument("--model", type=str, default=os.getenv("DEFAULT_MODEL"),
                          help="Custom model name")
    run_parser.add_argument("--report-out", type=str, default="agent_execution_report.md",
                          help="Output path for final execution report")

    # Explore command
    explore_parser = subparsers.add_parser("explore", help="Explore repository structure")
    explore_parser.add_argument("--target-repo", type=str, default="./target_repo",
                               help="Path to target repository")
    explore_parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")

    # Test LLM command
    test_llm_parser = subparsers.add_parser("test-llm", help="Test LLM integration")
    test_llm_parser.add_argument("--provider", type=str,
                                 default=os.getenv("DEFAULT_LLM_PROVIDER", "rule_engine"),
                                 help="LLM provider to test")
    test_llm_parser.add_argument("--model", type=str, default=os.getenv("DEFAULT_MODEL"),
                                 help="Model to test")
    test_llm_parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")

    # Test suite command
    test_parser = subparsers.add_parser("test", help="Run agent test suite")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1
    
    # Setup logging once after parsing and determining command
    setup_logging(args.verbose)

    if args.command == "run":
        run_agent(args)
    elif args.command == "explore":
        explore_repo(args)
    elif args.command == "test-llm":
        test_llm(args)
    elif args.command == "test":
        return run_tests(args)

    return 0

if __name__ == "__main__":
    sys.exit(main())
