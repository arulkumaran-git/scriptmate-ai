




from flask import Flask, render_template, request, jsonify

from database import (
    initialize_database,
    create_project,
    get_projects,
    save_scene,
    get_scenes
)

app = Flask(__name__)

initialize_database()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({
        "status": "SCRIPTMATE AI is running"
    })


# PROJECT API

@app.route("/api/projects", methods=["GET"])
def projects():
    all_projects = get_projects()

    return jsonify([
        {
            "id": project[0],
            "title": project[1],
            "created_at": project[2]
        }
        for project in all_projects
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


# SCENE API

@app.route("/api/projects/<int:project_id>/scenes", methods=["GET"])
def list_scenes(project_id):
    scenes = get_scenes(project_id)

    return jsonify([
        {
            "scene_number": scene[0],
            "content": scene[1]
        }
        for scene in scenes
    ])


@app.route("/api/projects/<int:project_id>/scenes", methods=["POST"])
def add_scene(project_id):
    data = request.get_json(silent=True) or {}

    content = data.get("content", "").strip()
    scene_number = data.get("scene_number")

    if not content or not isinstance(scene_number, int) or scene_number < 1:
        return jsonify({
            "error": "Valid scene number and content required"
        }), 400

    save_scene(project_id, scene_number, content)

    return jsonify({
        "message": "Scene saved successfully"
    }), 201


if __name__ == "__main__":
    app.run(debug=True)
