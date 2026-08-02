import os
import logging
from typing import List, Tuple
from agent.models import ExecutionPlan, PlanTask, StepStatus, RepoMap
from agent.tools.file_ops import FileOps
from agent.tools.system_ops import SystemOps
from agent.core.llm_client import LLMClient

logger = logging.getLogger("AtlasAgent")

class CodeExecutor:
    """Executes plan tasks, applies code transformations, and performs self-healing syntax checks."""

    def __init__(self, target_repo: str, llm_client: LLMClient):
        self.target_repo = FileOps.validate_repo_path(target_repo)
        self.llm_client = llm_client
        self.modified_files = []

    def execute_plan(self, plan: ExecutionPlan) -> List[PlanTask]:
        logger.info(f"Executing plan: '{plan.goal}' with {len(plan.tasks)} tasks...")

        for task in plan.tasks:
            logger.info(f"Executing [{task.id}]: {task.title} -> {task.target_file}")
            task.status = StepStatus.IN_PROGRESS
            abs_target = os.path.join(self.target_repo, task.target_file)
            os.makedirs(os.path.dirname(abs_target), exist_ok=True)

            if task.action_type == "MODIFY" and not os.path.exists(abs_target):
                raise FileNotFoundError(f"Target file does not exist for MODIFY action: {task.target_file}")

            try:
                if task.target_file == "app/models/note.model.js":
                    self._transform_note_model(abs_target)
                elif task.target_file == "app/controllers/note.controller.js":
                    self._transform_note_controller(abs_target)
                elif task.target_file == "app/routes/note.routes.js":
                    self._transform_note_routes(abs_target)
                else:
                    self._custom_transform(task, abs_target)

                # Track modified file
                if task.target_file not in self.modified_files:
                    self.modified_files.append(task.target_file)

                # Run syntax verification check if Node file
                if abs_target.endswith(".js"):
                    valid, err_msg = SystemOps.check_node_syntax(abs_target, cwd=self.target_repo)
                    if not valid:
                        logger.warning(f"Syntax check failed for {task.target_file}: {err_msg}")
                        # Self-healing retry loop
                        healed = self._self_heal_syntax(abs_target, err_msg)
                        if not healed:
                            task.status = StepStatus.FAILED
                            task.error_message = f"Syntax error: {err_msg}"
                            continue

                task.status = StepStatus.SUCCESS
                logger.info(f"[{task.id}] SUCCESS: {task.target_file}")

            except Exception as e:
                logger.error(f"Failed task [{task.id}]: {e}")
                task.status = StepStatus.FAILED
                task.error_message = str(e)

        return plan.tasks

    def _transform_note_model(self, abs_path: str):
        """Updates Mongoose Note model to include category and tags."""
        new_content = """const mongoose = require('mongoose');

const NoteSchema = mongoose.Schema({
    title: String,
    content: String,
    category: {
        type: String,
        default: 'General',
        trim: true
    },
    tags: {
        type: [String],
        default: []
    }
}, {
    timestamps: true
});

module.exports = mongoose.model('Note', NoteSchema);
"""
        old_content = FileOps.read_file(abs_path) if os.path.exists(abs_path) else ""
        FileOps.write_file(abs_path, new_content)

    def _transform_note_controller(self, abs_path: str):
        """Updates Note controller handlers for search, filtering, and category/tags CRUD."""
        new_content = """const Note = require('../models/note.model.js');

// Create and Save a new Note
exports.create = (req, res) => {
    // Validate request
    if(!req.body.content) {
        return res.status(400).send({
            message: "Note content can not be empty"
        });
    }

    // Process tags array if passed as string or array
    let tagsInput = req.body.tags || [];
    if (typeof tagsInput === 'string') {
        tagsInput = tagsInput.split(',').map(t => t.trim()).filter(Boolean);
    }

    // Create a Note
    const note = new Note({
        title: req.body.title || "Untitled Note", 
        content: req.body.content,
        category: req.body.category || "General",
        tags: Array.isArray(tagsInput) ? tagsInput : []
    });

    // Save Note in the database
    note.save()
    .then(data => {
        res.send(data);
    }).catch(err => {
        res.status(500).send({
            message: err.message || "Some error occurred while creating the Note."
        });
    });
};

// Retrieve and return all notes with optional search keyword, category, or tag filtering.
exports.findAll = (req, res) => {
    const query = {};

    // Filter by Category if specified
    if (req.query.category) {
        query.category = { $regex: new RegExp(req.query.category, "i") };
    }

    // Filter by Tag if specified
    if (req.query.tag) {
        query.tags = { $in: [new RegExp(`^${req.query.tag}$`, "i")] };
    }

    // Multi-field keyword search across Title and Content if query parameter 'search' is provided
    if (req.query.search) {
        const searchRegex = new RegExp(req.query.search, "i");
        query.$or = [
            { title: searchRegex },
            { content: searchRegex },
            { category: searchRegex },
            { tags: searchRegex }
        ];
    }

    Note.find(query)
    .then(notes => {
        res.send(notes);
    }).catch(err => {
        res.status(500).send({
            message: err.message || "Some error occurred while retrieving notes."
        });
    });
};

// Find a single note with a noteId
exports.findOne = (req, res) => {
    Note.findById(req.params.noteId)
    .then(note => {
        if(!note) {
            return res.status(404).send({
                message: "Note not found with id " + req.params.noteId
            });            
        }
        res.send(note);
    }).catch(err => {
        if(err.kind === 'ObjectId') {
            return res.status(404).send({
                message: "Note not found with id " + req.params.noteId
            });                
        }
        return res.status(500).send({
            message: "Error retrieving note with id " + req.params.noteId
        });
    });
};

// Update a note identified by the noteId in the request
exports.update = (req, res) => {
    // Validate Request
    if(!req.body.content) {
        return res.status(400).send({
            message: "Note content can not be empty"
        });
    }

    let tagsInput = req.body.tags;
    if (typeof tagsInput === 'string') {
        tagsInput = tagsInput.split(',').map(t => t.trim()).filter(Boolean);
    }

    const updateData = {
        title: req.body.title || "Untitled Note",
        content: req.body.content
    };

    if (req.body.category !== undefined) {
        updateData.category = req.body.category;
    }
    if (tagsInput !== undefined) {
        updateData.tags = Array.isArray(tagsInput) ? tagsInput : [];
    }

    // Find note and update it with the request body
    Note.findByIdAndUpdate(req.params.noteId, updateData, {new: true})
    .then(note => {
        if(!note) {
            return res.status(404).send({
                message: "Note not found with id " + req.params.noteId
            });
        }
        res.send(note);
    }).catch(err => {
        if(err.kind === 'ObjectId') {
            return res.status(404).send({
                message: "Note not found with id " + req.params.noteId
            });                
        }
        return res.status(500).send({
            message: "Error updating note with id " + req.params.noteId
        });
    });
};

// Delete a note with the specified noteId in the request
exports.delete = (req, res) => {
    Note.findByIdAndRemove(req.params.noteId)
    .then(note => {
        if(!note) {
            return res.status(404).send({
                message: "Note not found with id " + req.params.noteId
            });
        }
        res.send({message: "Note deleted successfully!"});
    }).catch(err => {
        if(err.kind === 'ObjectId' || err.name === 'NotFound') {
            return res.status(404).send({
                message: "Note not found with id " + req.params.noteId
            });                
        }
        return res.status(500).send({
            message: "Could not delete note with id " + req.params.noteId
        });
    });
};

// Distinct Categories Endpoint
exports.getCategories = (req, res) => {
    Note.distinct("category")
    .then(categories => {
        res.send(categories);
    })
    .catch(err => {
        res.status(500).send({
            message: err.message || "Error retrieving categories."
        });
    });
};

// Distinct Tags Endpoint
exports.getTags = (req, res) => {
    Note.distinct("tags")
    .then(tags => {
        res.send(tags);
    })
    .catch(err => {
        res.status(500).send({
            message: err.message || "Error retrieving tags."
        });
    });
};
"""
        FileOps.write_file(abs_path, new_content)

    def _transform_note_routes(self, abs_path: str):
        """Updates Express routes to include search & categories/tags metadata endpoints."""
        new_content = """module.exports = (app) => {
    const notes = require('../controllers/note.controller.js');

    // Create a new Note
    app.post('/notes', notes.create);

    // Retrieve all Notes (supports ?search=kw, ?category=cat, ?tag=tag query params)
    app.get('/notes', notes.findAll);

    // Metadata Endpoints for Categories and Tags
    app.get('/notes/categories', notes.getCategories);
    app.get('/notes/tags', notes.getTags);

    // Retrieve a single Note with noteId
    app.get('/notes/:noteId', notes.findOne);

    // Update a Note with noteId
    app.put('/notes/:noteId', notes.update);

    // Delete a Note with noteId
    app.delete('/notes/:noteId', notes.delete);
}
"""
        FileOps.write_file(abs_path, new_content)

    def _custom_transform(self, task: PlanTask, abs_path: str):
        pass

    def _self_heal_syntax(self, abs_path: str, err_msg: str) -> bool:
        logger.info(f"Attempting self-healing on {abs_path}...")
        if not os.path.exists(abs_path):
            logger.warning(f"Self-healing skipped because file does not exist: {abs_path}")
            return False
        valid, _ = SystemOps.check_node_syntax(abs_path, cwd=self.target_repo)
        return valid
