import os
import json
import logging
from typing import List, Dict
from agent.models import RepoMap, FileMetadata
from agent.tools.file_ops import FileOps
from agent.tools.search_ops import SearchOps

logger = logging.getLogger("AtlasAgent")

class RepoExplorer:
    """Autonomous Repository Explorer that analyzes code structure, framework, dependencies, and entrypoints."""

    def __init__(self, target_repo: str):
        self.target_repo = FileOps.validate_repo_path(target_repo)

    def explore(self) -> RepoMap:
        logger.info(f"Starting exploration of target repository at: {self.target_repo}")

        # 1. Discover file tree
        all_rel_files = FileOps.list_files_recursive(self.target_repo)
        file_metadatas = []

        for rel_path in all_rel_files:
            abs_path = os.path.join(self.target_repo, rel_path)
            size = os.path.getsize(abs_path) if os.path.exists(abs_path) else 0
            ext = os.path.splitext(rel_path)[1]
            file_metadatas.append(FileMetadata(
                rel_path=rel_path,
                abs_path=abs_path,
                extension=ext,
                size_bytes=size
            ))

        # 2. Inspect package.json / framework configuration
        framework = "Unknown"
        main_lang = "JavaScript"
        entrypoints = []

        package_json_path = os.path.join(self.target_repo, "package.json")
        if os.path.exists(package_json_path):
            try:
                pkg_data = json.loads(FileOps.read_file(package_json_path))
                deps = pkg_data.get("dependencies", {})
                if "express" in deps:
                    framework = "Express.js"
                if "mongoose" in deps:
                    framework += " + Mongoose (MongoDB)"
                if "main" in pkg_data:
                    entrypoints.append(pkg_data["main"])
            except Exception as e:
                logger.warning(f"Error parsing package.json: {e}")

        if not entrypoints and os.path.exists(os.path.join(self.target_repo, "server.js")):
            entrypoints.append("server.js")

        # 3. Discover Models, Controllers, Routes
        models = SearchOps.find_mongoose_models(self.target_repo)
        controllers = SearchOps.find_controllers(self.target_repo)
        routes = SearchOps.find_express_routes(self.target_repo)

        # Annotate purpose for key files
        for fm in file_metadatas:
            if fm.rel_path in models:
                fm.purpose = "Mongoose Data Schema Model"
            elif fm.rel_path in controllers:
                fm.purpose = "REST API Request Controller Handlers"
            elif fm.rel_path in routes:
                fm.purpose = "Express Endpoint Route Definitions"
            elif fm.rel_path == "server.js":
                fm.purpose = "Application Entry Point & DB Connection setup"

        repo_map = RepoMap(
            root_path=self.target_repo,
            framework=framework,
            main_language=main_lang,
            entrypoints=entrypoints,
            models=models,
            controllers=controllers,
            routes=routes,
            files=file_metadatas,
            summary=f"Discovered {len(file_metadatas)} source files in {framework} repository. Entrypoint: {', '.join(entrypoints)}."
        )

        logger.info(f"Exploration complete. Found {len(models)} models, {len(controllers)} controllers, {len(routes)} routes.")
        return repo_map
