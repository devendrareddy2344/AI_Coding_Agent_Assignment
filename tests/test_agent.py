import os
import unittest
import tempfile
import shutil
from agent.config import AgentConfig
from agent.core.explorer import RepoExplorer
from agent.core.planner import ExecutionPlanner
from agent.core.executor import CodeExecutor
from agent.core.verifier import CodeVerifier
from agent.core.llm_client import LLMClient
from agent.models import StepStatus
from agent.tools.file_ops import FileOps

class TestAtlasAgent(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.temp_dir, "app", "models"), exist_ok=True)
        os.makedirs(os.path.join(self.temp_dir, "app", "controllers"), exist_ok=True)
        os.makedirs(os.path.join(self.temp_dir, "app", "routes"), exist_ok=True)

        # Mock minimal node app
        with open(os.path.join(self.temp_dir, "package.json"), "w") as f:
            f.write('{"name": "test-notes", "dependencies": {"express": "4.16.3", "mongoose": "5.2.8"}}')

        with open(os.path.join(self.temp_dir, "server.js"), "w") as f:
            f.write('const express = require("express");')

        with open(os.path.join(self.temp_dir, "app", "models", "note.model.js"), "w") as f:
            f.write('const mongoose = require("mongoose"); module.exports = mongoose.model("Note", {});')

        with open(os.path.join(self.temp_dir, "app", "controllers", "note.controller.js"), "w") as f:
            f.write('exports.create = (req, res) => {}; exports.findAll = (req, res) => {};')

        with open(os.path.join(self.temp_dir, "app", "routes", "note.routes.js"), "w") as f:
            f.write('module.exports = (app) => {};')

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_repo_explorer(self):
        explorer = RepoExplorer(target_repo=self.temp_dir)
        repo_map = explorer.explore()
        self.assertIn("Express", repo_map.framework)
        self.assertEqual(len(repo_map.models), 1)
        self.assertEqual(len(repo_map.controllers), 1)

    def test_execution_planner(self):
        explorer = RepoExplorer(target_repo=self.temp_dir)
        repo_map = explorer.explore()
        llm_client = LLMClient(provider="rule_engine")
        planner = ExecutionPlanner(llm_client=llm_client)
        plan = planner.create_plan(repo_map, "Enhance the app architecture, add validation and better error handling, and improve note search and organization.")
        self.assertGreaterEqual(len(plan.tasks), 2)

    def test_llm_config_from_environment(self):
        os.environ["GEMINI_API_KEY"] = "test-gemini-key"

        llm_client = LLMClient(provider="gemini")

        self.assertEqual(llm_client.api_key, "test-gemini-key")
        
        # Clean up
        del os.environ["GEMINI_API_KEY"]

    def test_code_executor_and_verifier(self):
        explorer = RepoExplorer(target_repo=self.temp_dir)
        repo_map = explorer.explore()
        llm_client = LLMClient(provider="rule_engine")
        planner = ExecutionPlanner(llm_client=llm_client)
        plan = planner.create_plan(repo_map, "Enhance the app architecture, add validation and better error handling, and improve note search and organization.")

        executor = CodeExecutor(target_repo=self.temp_dir, llm_client=llm_client)
        completed = executor.execute_plan(plan)

        # Check that at least the model transformation succeeded
        model_task = [t for t in completed if "model" in t.target_file.lower()]
        if model_task:
            self.assertEqual(model_task[0].status, StepStatus.SUCCESS)

        verifier = CodeVerifier(target_repo=self.temp_dir)
        results = verifier.verify()
        self.assertTrue(results.syntax_passed)

    def test_invalid_repo_path_url(self):
        invalid_path = "https://github.com/kusinitheja5-sketch/Notes.git"
        with self.assertRaises(ValueError):
            FileOps.validate_repo_path(invalid_path)

    def test_invalid_repo_path_url_like_local(self):
        invalid_path = "./https://github.com/kusinitheja5-sketch/Notes.git"
        with self.assertRaises(ValueError):
            FileOps.validate_repo_path(invalid_path)

if __name__ == "__main__":
    unittest.main()
