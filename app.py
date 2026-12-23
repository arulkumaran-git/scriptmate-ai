

from flask import Flask, render_template, request, jsonify

from database import (
    initialize_database,
    create_project,
    get_projects,
    save_scene,
    get_scenes,
    save_character,
    get_characters,
    save_story_note,
    get_story_notes
)

app = Flask(__name__)

initialize_database()


# HOME PAGE

@app.route("/")
def home():
    return render_template("index.html")


# HEALTH CHECK

@app.route("/health")
def health():
    return jsonify({
        "status": "SCRIPTMATE AI is running",
        "version": "1.0"
    })


# PROJECT MANAGEMENT

@app.route("/api/projects", methods=["GET"])
def projects():
    all_projects = get_projects()

    return jsonify([
        {
            "id": p[0],
            "title": p[1],
            "created_at": p[2]
        }
        for p in all_projects
    ])


@app.route("/api/projects", methods=["POST"])
def add_project():
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()

    if not title:
        return jsonify({"error": "Project title is required"}), 400

    project_id = create_project(title)

    return jsonify({
        "message": "Project created successfully",
        "project_id": project_id,
        "title": title
    }), 201


# SCENE MANAGEMENT

@app.route("/api/projects/<int:project_id>/scenes", methods=["GET"])
def list_scenes(project_id):
    scenes = get_scenes(project_id)

    return jsonify([
        {
            "scene_number": s[0],
            "content": s[1]
        }
        for s in scenes
    ])


@app.route("/api/projects/<int:project_id>/scenes", methods=["POST"])
def add_scene(project_id):
    data = request.get_json(silent=True) or {}

    content = data.get("content", "").strip()
    scene_number = data.get("scene_number")

    if not content or type(scene_number) is not int or scene_number < 1:
        return jsonify({
            "error": "Valid scene number and content required"
        }), 400

    save_scene(project_id, scene_number, content)

    return jsonify({
        "message": "Scene saved successfully"
    }), 201


# CHARACTER MANAGEMENT

@app.route("/api/projects/<int:project_id>/characters", methods=["GET"])
def list_characters(project_id):
    characters = get_characters(project_id)

    return jsonify([
        {
            "name": c[0],
            "description": c[1]
        }
        for c in characters
    ])


@app.route("/api/projects/<int:project_id>/characters", methods=["POST"])
def add_character(project_id):
    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    description = data.get("description", "").strip()

    if not name:
        return jsonify({"error": "Character name is required"}), 400

    save_character(project_id, name, description)

    return jsonify({
        "message": "Character saved successfully"
    }), 201


# STORY MEMORY

@app.route("/api/projects/<int:project_id>/notes", methods=["GET"])
def list_notes(project_id):
    notes = get_story_notes(project_id)

    return jsonify([
        {"note": note[0]}
        for note in notes
    ])


@app.route("/api/projects/<int:project_id>/notes", methods=["POST"])
def add_note(project_id):
    data = request.get_json(silent=True) or {}
    note = data.get("note", "").strip()

    if not note:
        return jsonify({"error": "Story note is required"}), 400

    save_story_note(project_id, note)

    return jsonify({
        "message": "Story note saved successfully"
    }), 201


if __name__ == "__main__":
    app.run(debug=True)
