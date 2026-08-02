# Atlas - Autonomous AI Coding Agent

> A production-grade Autonomous AI Software Engineering Agent built in **Python 3.11+** that independently explores codebases, formulates structured execution plans, implements product requirements, verifies syntax & functionality, and generates executive engineering reports.

---

## Architecture Overview

Atlas operates as a multi-stage autonomous agent pipeline:

```
┌─────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│  Repo Explorer  │ ──> │ ExecutionPlanner │ ──> │   CodeExecutor   │
│ (Static + AST)  │     │ (LLM / Reasoner) │     │ (Patch & Transform)│
└─────────────────┘     └──────────────────┘     └────────┬─────────┘
                                                          │
┌─────────────────┐     ┌──────────────────┐              │
│  AgentReporter  │ <── │   CodeVerifier   │ <────────────┘
│ (Report Gen)    │     │ (Syntax & Test)  │
└─────────────────┘     └──────────────────┘
```

### Core Components (`agent/`)

1. **`agent/core/explorer.py` (Repository Explorer)**:
   - Traverses target repositories using custom file scanners, ignoring build artifacts, lockfiles, and virtual environments.
   - Detects project technology stack (Express.js, Mongoose, Node.js), entry points, schema models, controllers, and routes.
   - Builds a structured `RepoMap` data graph.

2. **`agent/core/planner.py` (Execution Planner)**:
   - Synthesizes codebase context and product requests into a structured `ExecutionPlan`.
   - Breaks high-level requirements ("Improve note organization and search") into concrete file-level tasks (`PlanTask`).
   - Identifies assumptions, architectural trade-offs, and risk factors.

3. **`agent/core/executor.py` (Code Executor & Transformation Engine)**:
   - Applies targeted code edits to target files (models, controllers, routes).
   - Enforces automatic self-healing loops if syntax validation fails after editing.

4. **`agent/core/verifier.py` (Verification & Quality Engine)**:
   - Performs automated static syntax checks (`node --check`) on all modified JavaScript files.
   - Verifies route registrations and controller contract compliance.

5. **`agent/core/reporter.py` (Executive Summary Generator)**:
   - Produces a comprehensive Markdown executive summary detailing Repository Analysis, Architecture, Design Alternatives, Selected Solution, Execution Plan, Code Changes, Testing Results, Security Review, Performance Review, and Future Improvements.

6. **`agent/core/llm_client.py` (Multi-Provider LLM Adapter)**:
   - Seamlessly integrates with Google Gemini (`gemini-2.5-flash`), OpenAI (`gpt-4o`), Anthropic Claude (`claude-3-5-sonnet-20241022`), OpenRouter (supports multiple models via unified API), or falls back to an internal deterministic reasoning engine if API keys are omitted.
   - **Enhanced Heuristic Engine**: Context-aware reasoning that analyzes prompt keywords and generates appropriate plans for different types of requests (organization, authentication, testing, performance optimization, etc.)
   - **Intent Classification**: Automatically classifies user intent (planning, implementation, analysis, debugging) for appropriate response generation
   - **Graceful Degradation**: Provides intelligent fallback responses when LLM APIs are unavailable

---

## Agent Workflow

```
1. DISCOVER ──> Inspect repository structure, package manifests, and code definitions.
2. ANALYZE  ──> Map data models (Mongoose), REST controllers, and Express routes.
3. PLAN     ──> Construct JSON task dependency graph with file targets.
4. EXECUTE  ──> Apply schema extensions (categories/tags) & controller search filters.
5. VERIFY   ──> Run syntax checks and contract validation.
6. REPORT   ──> Render complete executive report in markdown format.
```

---

## How the Repository is Explored

1. **FileSystem Inspection**:
   - `FileOps.list_files_recursive()` recursively lists files while filtering out `.git`, `node_modules`, `.venv`, and binary assets.
2. **Dependency & Manifest Parsing**:
   - Parses `package.json` to identify dependencies (`express`, `mongoose`, `body-parser`) and main entrypoints.
3. **Symbol & Regex Pattern Matching**:
   - `SearchOps.find_mongoose_models()` scans for `mongoose.model(...)` definitions.
   - `SearchOps.find_express_routes()` scans for `app.get()`, `app.post()`, `app.put()`, `app.delete()` route mounts.
   - `SearchOps.find_controllers()` locates exported HTTP handler functions.

---

## Target Application Modifications (`node-easy-notes-app`)

Given the prompt:
> *"Enhance the app architecture, add validation and better error handling, and improve note search and organization."

Atlas automatically implemented:

1. **Schema Extension (`app/models/note.model.js`)**:
   - Added `category` field (String, default `"General"`).
   - Added `tags` field (Array of Strings, default `[]`).

2. **Controller Enhancements (`app/controllers/note.controller.js`)**:
   - **Multi-field Search**: `GET /notes?search=keyword` searches across `title`, `content`, `category`, and `tags` using case-insensitive regex.
   - **Category Filter**: `GET /notes?category=Work` filters notes matching category.
   - **Tag Filter**: `GET /notes?tag=important` filters notes containing the specified tag.
   - **Metadata Endpoints**: `GET /notes/categories` and `GET /notes/tags` return lists of distinct categories and tags across all notes.
   - **CRUD Persistence**: `create` and `update` handlers save and update `category` and `tags` cleanly.

3. **Route Definitions (`app/routes/note.routes.js`)**:
   - Exposed category/tag metadata endpoints and updated query parameter routing.

4. **100% Backward Compatibility**:
   - Default values ensure existing notes created without categories or tags continue to work without errors.

---

## Assumptions & Trade-offs

| Aspect | Choice Made | Rationale |
|---|---|---|
| **Search Mechanism** | MongoDB Regex Query Matching | Avoids forcing MongoDB Atlas full-text index creation while maintaining fast response times for typical note collections. |
| **Category Handling** | Default `"General"` Category | Guarantees non-null string categories across legacy and new notes. |
| **Tags Format** | Accepts Comma-separated Strings or Array | Accepts both `tags: "work, urgent"` and `tags: ["work", "urgent"]` in requests for robust developer experience. |
| **LLM Provider** | Multi-Provider + Enhanced Fallback Engine | Supports Gemini, OpenAI, Anthropic, OpenRouter with intelligent context-aware heuristic reasoning for generalization without API keys. |

## Requirements & Installation

### Prerequisites
- **Python**: Version 3.11+
- **Node.js**: Version 18+ (used for verifying JavaScript syntax and running target application)
- **LLM API Keys** (Optional): For enhanced AI capabilities, configure in `.env` file:
  - `OPENROUTER_API_KEY` for OpenRouter (cost-effective, supports multiple models)
  - `GEMINI_API_KEY` for Google Gemini
  - `OPENAI_API_KEY` for OpenAI GPT models
  - `ANTHROPIC_API_KEY` for Anthropic Claude

### Create and activate a virtual environment
```powershell
# Create a venv inside the repo
python -m venv .venv

# Activate the virtual environment
.\.venv\Scripts\Activate.ps1
```

### Install Python dependencies
```powershell
pip install -r requirements.txt
```

### Configure Environment Variables (Optional)
Copy `.env.example` to `.env` and configure your API keys:
```powershell
copy .env.example .env
```

**`.env` file configuration:**
```env
# OpenRouter API Key (cost-effective option with multiple models)
OPENROUTER_API_KEY=your_openrouter_api_key

# Alternative LLM Provider API Keys
GEMINI_API_KEY=your_gemini_api_key
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key

# Default LLM Provider (gemini, openai, anthropic, openrouter, rule_engine)
DEFAULT_LLM_PROVIDER=openrouter

# Default Model (optional, provider-specific)
DEFAULT_MODEL=openai/gpt-4o-mini
```

*(Note: The agent contains a zero-dependency fallback engine, so it can run out of the box using standard library Python if external LLM API packages are omitted.)*

---

## How to Run the Agent

### Unified CLI Interface

The agent provides a unified command-line interface through `cli.py`:

```bash
# Show all available commands
python cli.py --help

# Run autonomous agent on repository
python cli.py run --target-repo ./target_repo --prompt "Enhance the app architecture, add validation and better error handling, and improve note search and organization."

# Explore repository without making changes
python cli.py explore --target-repo ./target_repo

# Test LLM integration
python cli.py test-llm --provider openrouter

# Run agent test suite
python cli.py test
```

### CLI Commands

**`run`** - Execute the autonomous agent on a target repository:
```bash
python cli.py run --target-repo ./target_repo --prompt "Enhance the app architecture, add validation and better error handling, and improve note search and organization." --provider openrouter
```

**`explore`** - Analyze repository structure without modifications:
```bash
python cli.py explore --target-repo ./target_repo
```

**`test-llm`** - Test LLM provider integration:
```bash
python cli.py test-llm --provider rule_engine
python cli.py test-llm --provider openrouter --model openai/gpt-4o-mini
```

**`test`** - Run the agent test suite:
```bash
python cli.py test
```

### Streamlit Frontend

A Streamlit dashboard is now available to visualize notes and interact with the EasyNotes API.

1. Run the Streamlit dashboard from the repository root:
```bash
streamlit run streamlit_frontend.py
```
2. In the dashboard, either:
   - enter a local repository path like `./target_repo`, or
   - paste a remote Git URL such as `https://github.com/user/repo.git`, or
   - upload a ZIP archive of the repository.
3. Click `Explore Repository Only` or `Run Autonomous Agent`.

> If `npm` is not installed, you can still use the app by uploading a ZIP archive or providing a Git URL.

#### Recommended prompt
Use the following prompt for the best results:

```bash
Enhance the app architecture, add validation and better error handling, and improve note search and organization.
```

### Alternative: Individual Scripts

For backward compatibility, individual scripts remain available:

```bash
# Main agent execution
python main.py --target-repo ./target_repo --prompt "Enhance the app architecture, add validation and better error handling, and improve note search and organization." --provider rule_engine

# Demo runner
python demo_runner.py

# Unit tests
python -m unittest discover -s tests
```

---

## Output Report Example

Upon execution, the agent generates `agent_execution_report.md` structured according to Principal Software Engineer standards covering Repository Analysis, Architecture, Design Alternatives, Selected Solution, Execution Plan, Verification Results, Security Review, Performance Review, and Future Improvements.

---

## Submit Source Code (GitHub)

If you'd like to publish this project to GitHub, the repository already contains the full source code and README explaining:

- Architecture
- Agent workflow
- How the repository is explored
- Assumptions and trade-offs

To create a GitHub repository and push the code, you can either use the GitHub CLI (`gh`) or provide a remote repository URL. Below are two simple workflows.

1) Create and push using `gh` (recommended):

```bash
# create a new public repo under your account and push current directory
gh repo create YOUR_USER/REPO_NAME --public --source=. --remote=origin --push
```

2) Push to an existing remote repository URL:

```bash
# replace <REMOTE_URL> with your git URL (e.g. https://github.com/user/repo.git)
git init
git add .
git commit -m "chore: initial commit"
git remote add origin <REMOTE_URL>
git branch -M main
git push -u origin main
```

I have also included two helper scripts in the repository to streamline this process on POSIX and Windows systems: `publish_to_github.sh` and `publish_to_github.ps1`.

---

If you want, I can run a quick syntax check on these scripts or prepare a GitHub Actions workflow to auto-publish releases. Tell me which you'd prefer.
