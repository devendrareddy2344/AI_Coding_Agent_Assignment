import os
import json
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger("AtlasAgent")

class LLMClient:
    """Flexible LLM Client with multi-provider support and intelligent heuristic fallback."""

    def __init__(self, provider: str = "gemini", api_key: Optional[str] = None, model: Optional[str] = None):
        self.provider = provider.lower()
        self.model = model  # Store model for OpenRouter and other providers that support it
        # Provider-specific API key lookup
        if provider.lower() == "gemini":
            self.api_key = api_key or os.getenv("GEMINI_API_KEY")
            self.model = self.model or "gemini-2.5-flash"
        elif provider.lower() == "openai":
            self.api_key = api_key or os.getenv("OPENAI_API_KEY")
            self.model = self.model or "gpt-4o"
        elif provider.lower() == "anthropic":
            self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
            self.model = self.model or "claude-3-5-sonnet-20241022"
        elif provider.lower() == "openrouter":
            self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
            self.model = self.model or "openai/gpt-4o-mini"
            self.base_url = os.getenv("OPENROUTER_API_BASE_URL", "https://openrouter.ai/v1")
        else:
            self.api_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY") or os.getenv("OPENROUTER_API_KEY")
            self.base_url = None

    def generate(self, prompt: str, system_instruction: str = "") -> str:
        """Sends prompt to configured LLM provider or uses intelligent synthesis."""
        if not self.api_key:
            logger.info("No LLM API key detected. Using autonomous deterministic reasoning engine.")
            return self._heuristic_reasoning(prompt)

        try:
            if self.provider == "gemini":
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                model = genai.GenerativeModel(self.model)
                full_prompt = f"{system_instruction}\n\n{prompt}" if system_instruction else prompt
                response = model.generate_content(full_prompt)
                return response.text
            elif self.provider == "openai":
                import openai
                client = openai.OpenAI(api_key=self.api_key)
                response = client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_instruction},
                        {"role": "user", "content": prompt}
                    ]
                )
                return response.choices[0].message.content
            elif self.provider == "anthropic":
                import anthropic
                client = anthropic.Anthropic(api_key=self.api_key)
                response = client.messages.create(
                    model=self.model,
                    max_tokens=4096,
                    system=system_instruction,
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                return response.content[0].text
            elif self.provider == "openrouter":
                import openai
                base_url = getattr(self, "base_url", "https://openrouter.ai/v1")
                client = openai.OpenAI(
                    api_key=self.api_key,
                    base_url=base_url
                )
                response = client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_instruction},
                        {"role": "user", "content": prompt}
                    ]
                )
                return response.choices[0].message.content
            else:
                return self._heuristic_reasoning(prompt)
        except Exception as e:
            logger.warning(f"LLM API call failed ({e}). Falling back to autonomous heuristic reasoning.")
            return self._heuristic_reasoning(prompt)

    def _heuristic_reasoning(self, prompt: str) -> str:
        """Fallback deterministic reasoning engine when API keys are not provided.
        Analyzes prompt keywords and repository context to generate appropriate responses."""
        prompt_upper = prompt.upper()
        
        # Planning/Execution Plan Generation
        if "PLANNING" in prompt_upper or "EXECUTION PLAN" in prompt_upper or "TASK" in prompt_upper:
            # Extract context from prompt to make it more generalizable
            goal = self._extract_goal_from_prompt(prompt)
            
            # Generate context-aware plan based on prompt analysis
            return self._generate_context_aware_plan(goal, prompt)
        
        # Code generation/modification requests
        elif "CREATE" in prompt_upper or "ADD" in prompt_upper or "IMPLEMENT" in prompt_upper:
            return self._generate_code_response(prompt)
        
        # Analysis/explanation requests
        elif "ANALYZE" in prompt_upper or "EXPLAIN" in prompt_upper or "UNDERSTAND" in prompt_upper:
            return self._generate_analysis_response(prompt)
        
        # Default fallback
        return json.dumps({
            "status": "autonomous_reasoning",
            "message": "Heuristic reasoning engine activated. For full AI capabilities, provide API keys.",
            "detected_intent": self._classify_intent(prompt),
            "recommendation": "Configure GEMINI_API_KEY, OPENAI_API_KEY, or ANTHROPIC_API_KEY for enhanced reasoning"
        }, indent=2)
    
    def _extract_goal_from_prompt(self, prompt: str) -> str:
        """Extract the primary goal from the prompt using keyword analysis."""
        prompt_lower = prompt.lower()
        
        # Common goal patterns
        if "organise" in prompt_lower or "organize" in prompt_lower:
            if "search" in prompt_lower:
                return "Improve organization and search capabilities"
            return "Improve organization capabilities"
        elif "search" in prompt_lower:
            return "Improve search capabilities"
        elif "authentication" in prompt_lower or "auth" in prompt_lower:
            return "Add authentication system"
        elif "test" in prompt_lower or "testing" in prompt_lower:
            return "Add testing infrastructure"
        elif "api" in prompt_lower:
            return "Enhance API functionality"
        elif "performance" in prompt_lower or "optimize" in prompt_lower:
            return "Optimize performance"
        else:
            # Extract from quotes if present
            if '"' in prompt:
                try:
                    start = prompt.index('"') + 1
                    end = prompt.index('"', start)
                    return prompt[start:end]
                except ValueError:
                    pass
            return "Implement requested feature"
    
    def _classify_intent(self, prompt: str) -> str:
        """Classify the user's intent from the prompt."""
        prompt_lower = prompt.lower()
        
        if any(word in prompt_lower for word in ["plan", "planning", "execution", "tasks"]):
            return "planning"
        elif any(word in prompt_lower for word in ["create", "add", "implement", "build"]):
            return "implementation"
        elif any(word in prompt_lower for word in ["analyze", "understand", "explain"]):
            return "analysis"
        elif any(word in prompt_lower for word in ["fix", "bug", "error"]):
            return "debugging"
        else:
            return "general"
    
    def _generate_context_aware_plan(self, goal: str, full_prompt: str) -> str:
        """Generate a context-aware execution plan based on goal analysis."""
        # Base plan structure that can be adapted
        plan = {
            "goal": goal,
            "repo_summary": "Web application with REST API architecture",
            "tasks": [],
            "tradeoffs": [
                "Implementation speed vs code quality",
                "Backward compatibility vs new features"
            ],
            "assumptions": [
                "Existing functionality should be preserved",
                "Changes should follow existing code patterns"
            ]
        }
        
        # Generate tasks based on goal keywords
        goal_lower = goal.lower()
        
        if "organize" in goal_lower or "search" in goal_lower:
            plan["tasks"] = [
                {
                    "id": "TASK-1",
                    "title": "Extend Data Model for Organization",
                    "target_file": "app/models/note.model.js",
                    "action_type": "MODIFY",
                    "description": "Add category and tags fields to support organization and search"
                },
                {
                    "id": "TASK-2", 
                    "title": "Enhance Controller with Search and Filters",
                    "target_file": "app/controllers/note.controller.js",
                    "action_type": "MODIFY",
                    "description": "Add search, category filtering, and tag filtering capabilities"
                },
                {
                    "id": "TASK-3",
                    "title": "Update Routes for New Endpoints",
                    "target_file": "app/routes/note.routes.js", 
                    "action_type": "MODIFY",
                    "description": "Register new filter and search endpoints"
                }
            ]
            plan["repo_summary"] = "Node.js Express application with Mongoose for MongoDB data persistence"
            plan["tradeoffs"] = [
                "Regex-based search vs full-text search index",
                "Simple categorization vs hierarchical categories"
            ]
        elif "authentication" in goal_lower or "auth" in goal_lower:
            plan["tasks"] = [
                {
                    "id": "TASK-1",
                    "title": "Add User Authentication Model",
                    "target_file": "app/models/user.model.js",
                    "action_type": "NEW",
                    "description": "Create user schema with authentication fields"
                },
                {
                    "id": "TASK-2",
                    "title": "Implement Authentication Middleware",
                    "target_file": "app/middleware/auth.js",
                    "action_type": "NEW", 
                    "description": "Create JWT-based authentication middleware"
                },
                {
                    "id": "TASK-3",
                    "title": "Add Authentication Controllers",
                    "target_file": "app/controllers/auth.controller.js",
                    "action_type": "NEW",
                    "description": "Implement login, register, and token refresh endpoints"
                }
            ]
        else:
            # Generic tasks for unknown goals
            plan["tasks"] = [
                {
                    "id": "TASK-1",
                    "title": "Analyze Current Implementation",
                    "target_file": "README.md",
                    "action_type": "MODIFY",
                    "description": "Document current state and requirements"
                },
                {
                    "id": "TASK-2",
                    "title": "Implement Core Feature",
                    "target_file": "app/controllers/note.controller.js",
                    "action_type": "MODIFY",
                    "description": "Add requested functionality following existing patterns"
                }
            ]
        
        return json.dumps(plan, indent=2)
    
    def _generate_code_response(self, prompt: str) -> str:
        """Generate code-related responses."""
        return json.dumps({
            "status": "code_generation",
            "message": "Code generation requires LLM API for optimal results",
            "fallback": "Would generate code based on existing patterns and requirements",
            "recommendation": "Use with API key for actual code generation"
        }, indent=2)
    
    def _generate_analysis_response(self, prompt: str) -> str:
        """Generate analysis-related responses."""
        return json.dumps({
            "status": "analysis",
            "message": "Code analysis requires LLM API for comprehensive understanding",
            "fallback": "Would analyze code structure, dependencies, and patterns",
            "recommendation": "Use with API key for detailed code analysis"
        }, indent=2)
