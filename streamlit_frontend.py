import os
import re
import subprocess
import zipfile
import tempfile
import shutil
from pathlib import Path

import streamlit as st
from agent.core.explorer import RepoExplorer
from agent.core.planner import ExecutionPlanner
from agent.core.executor import CodeExecutor
from agent.core.verifier import CodeVerifier
from agent.core.llm_client import LLMClient
from agent.tools.file_ops import FileOps

st.set_page_config(page_title="EasyNotes Agent Dashboard", page_icon="🧠", layout="wide")

DEFAULT_PROMPT = "Enhance the app architecture, add validation and better error handling, and improve note search and organization."

st.title("EasyNotes Agent Dashboard")
st.markdown(
    "This Streamlit dashboard lets you explore a local repository, run the autonomous agent, and review the generated report without requiring a separate Node backend."
)

repo_root = None
extracted_temp_dir = None
cloned_repo_dir = None
run_agent = False
explore_only = False

GIT_URL_PATTERN = re.compile(r'^(?:git@|https?://|ssh://|git\+https?://|git\+ssh://).+$', re.IGNORECASE)


def resolve_repo_root(candidate_root: str) -> str:
    candidate_path = Path(candidate_root).resolve()
    # If already points at the expected app structure, return it directly.
    if (candidate_path / "app" / "models" / "note.model.js").exists():
        return str(candidate_path)

    # Search for the repository root by locating the app/models/note.model.js file.
    matches = list(candidate_path.rglob("app/models/note.model.js"))
    if matches:
        return str(matches[0].parents[2])

    # If the extracted archive contains a single top-level folder, try that folder.
    subdirs = [p for p in candidate_path.iterdir() if p.is_dir()]
    if len(subdirs) == 1:
        candidate_path = subdirs[0].resolve()
        if (candidate_path / "app" / "models" / "note.model.js").exists():
            return str(candidate_path)

    return str(candidate_path)


with st.sidebar:
    st.header("Repository Input")
    with st.form("repo_form"):
        repo_path = st.text_input("Local repository path", value="./target_repo")
        uploaded_zip = st.file_uploader("Upload repository ZIP archive", type=["zip"])
        st.markdown(
            "If you cannot use npm/node, upload a repository ZIP archive instead of a local path. "
            "The app will extract it temporarily and analyze it directly."
        )
        st.markdown("---")
        st.header("Agent Configuration")
        provider = st.selectbox("LLM provider", ["rule_engine", "openrouter", "openai", "anthropic", "gemini"])
        model = st.text_input("Model name (optional)", value="")
        prompt = st.text_area("Prompt", value=DEFAULT_PROMPT, height=130)
        action = st.radio("Action", ["Explore Repository Only", "Run Autonomous Agent"])
        submitted = st.form_submit_button("Submit")

    if submitted:
        if action == "Explore Repository Only":
            explore_only = True
        elif action == "Run Autonomous Agent":
            run_agent = True


def is_git_remote_url(value: str) -> bool:
    return bool(GIT_URL_PATTERN.match(value.strip()))


def clone_remote_repo(url: str) -> str:
    git_exe = shutil.which("git")
    if not git_exe:
        raise RuntimeError("Git is not available in PATH. Install Git or use a local repository path or ZIP upload.")
    temp_dir = Path(tempfile.mkdtemp(prefix="easy_notes_repo_clone_"))
    command = [git_exe, "clone", "--depth", "1", url, str(temp_dir)]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise RuntimeError(f"Git clone failed: {result.stderr.strip() or result.stdout.strip()}")
    return str(temp_dir)


if uploaded_zip is not None:
    temp_dir = Path(tempfile.mkdtemp(prefix="easy_notes_repo_"))
    extracted_temp_dir = temp_dir
    with zipfile.ZipFile(uploaded_zip, "r") as zf:
        zf.extractall(temp_dir)
    repo_root = resolve_repo_root(str(temp_dir))
    st.success(f"Uploaded repository extracted to temporary folder: {repo_root}")
elif repo_path:
    candidate = repo_path.strip()
    if is_git_remote_url(candidate):
        try:
            cloned_repo_dir = clone_remote_repo(candidate)
            repo_root = resolve_repo_root(cloned_repo_dir)
            st.success(f"Cloned remote repository to temporary folder: {repo_root}")
        except Exception as e:
            st.error(f"Remote repository clone failed: {e}")
            repo_root = None
    else:
        repo_root = resolve_repo_root(candidate)

if repo_root:
    try:
        validated_repo_path = FileOps.validate_repo_path(repo_root)
    except Exception as e:
        st.error(f"Repository path validation failed: {e}")
        validated_repo_path = None
else:
    validated_repo_path = None

if validated_repo_path:
    st.markdown(f"**Repository root:** `{validated_repo_path}`")

    if explore_only or run_agent:
        try:
            explorer = RepoExplorer(validated_repo_path)
            repo_map = explorer.explore()
        except Exception as e:
            st.error(f"Repository exploration failed: {e}")
            repo_map = None
    else:
        repo_map = None

    if repo_map is not None:
        st.markdown("## Repository Summary")
        st.write(f"**Framework**: {repo_map.framework}")
        st.write(f"**Language**: {repo_map.main_language}")
        st.write(f"**Entrypoints**: {', '.join(repo_map.entrypoints) if repo_map.entrypoints else 'None'}")
        st.write(f"**Files discovered**: {len(repo_map.files)}")
        st.write(f"**Models**: {len(repo_map.models)}")
        st.write(f"**Controllers**: {len(repo_map.controllers)}")
        st.write(f"**Routes**: {len(repo_map.routes)}")

        with st.expander("View discovered files"):
            file_rows = [f"- {f.rel_path} ({f.extension}, {f.size_bytes} bytes)" for f in repo_map.files]
            st.write("\n".join(file_rows))

        if run_agent:
            st.markdown("## Running Autonomous Agent")
            try:
                llm_client = LLMClient(provider=provider, model=model or None)
                planner = ExecutionPlanner(llm_client=llm_client)
                plan = planner.create_plan(repo_map=repo_map, user_request=prompt)
                executor = CodeExecutor(target_repo=validated_repo_path, llm_client=llm_client)
                completed_tasks = executor.execute_plan(plan)
                verifier = CodeVerifier(target_repo=validated_repo_path)
                verification_results = verifier.verify()

                st.success("Agent execution complete.")
                st.markdown("### Execution Plan")
                for task in completed_tasks:
                    status_icon = "✅" if task.status.name == "SUCCESS" else "⚠️" if task.status.name == "FAILED" else "⏳"
                    st.write(f"{status_icon} **{task.id}**: {task.title} — `{task.target_file}` ({task.status.name})")
                    if task.error_message:
                        st.write(f"  - Error: {task.error_message}")

                st.markdown("### Modified Files")
                for modified_file in executor.modified_files:
                    st.write(f"- `{modified_file}`")

                st.markdown("### Verification Results")
                st.write(f"- Syntax passed: {verification_results.syntax_passed}")
                st.write(f"- Overall passed: {verification_results.passed}")
                if verification_results.errors:
                    st.write("- Errors:")
                    for err in verification_results.errors:
                        st.write(f"  - {err}")

                report_md = st.empty()
                report_text = executor.llm_client.generate if False else None
                report_value = None
                try:
                    report_value = CodeExecutor(target_repo=validated_repo_path, llm_client=llm_client)
                except Exception:
                    report_value = None

                from agent.core.reporter import AgentReporter
                report = AgentReporter.generate_report(
                    user_request=prompt,
                    repo_map=repo_map,
                    plan=plan,
                    modified_files=executor.modified_files,
                    verification=verification_results
                )

                st.markdown("### Generated Report")
                st.code(report, language="markdown")
                st.download_button("Download report", report, file_name="agent_execution_report.md", mime="text/markdown")

            except Exception as e:
                st.error(f"Agent execution failed: {e}")

    if not explore_only and not run_agent:
        st.info("Press 'Explore Repository Only' to inspect the repo, or 'Run Autonomous Agent' to execute the agent on the repo.")

if extracted_temp_dir is not None:
    st.markdown("---")
    if st.button("Clean extracted temporary repository"):
        shutil.rmtree(extracted_temp_dir, ignore_errors=True)
        st.success("Temporary repository files removed.")
