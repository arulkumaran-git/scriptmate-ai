import os
from flask import Flask, render_template, request, jsonify
from google import genai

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


# GEMINI AI CLIENT

def get_gemini_client():
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is not configured.")

    return genai.Client(api_key=api_key)


# HOME PAGE

@app.route("/")
def home():
    return render_template("index.html")


# HEALTH CHECK

@app.route("/health")
def health():
    return jsonify({
        "status": "SCRIPTMATE AI is running",
        "version": "1.1"
    })


# AI SCENE IDEAS

@app.route("/api/generate-ideas", methods=["POST"])
def generate_ideas():
    data = request.get_json(silent=True) or {}
    screenplay = data.get("screenplay", "").strip()

    if not screenplay:
        return jsonify({
            "error": "Please write or paste your screenplay first."
        }), 400

    if len(screenplay) > 20000:
        return jsonify({
            "error": "Screenplay is too long. Please send up to 20,000 characters at a time."
        }), 400

    prompt = f"""
You are SCRIPTMATE AI, a professional screenplay development assistant.

Study the screenplay carefully before suggesting anything.

SCREENPLAY:
{screenplay}

YOUR TASK:
Generate exactly THREE distinct possible directions for the next scene.

OPTION 1 - UNEXPECTED:
A surprising, suspenseful direction that feels earned by the existing story.

OPTION 2 - EMOTIONAL:
A powerful character-driven direction with meaningful emotional impact.

OPTION 3 - BOLD CINEMATIC:
An unusual, visually memorable direction that could create a strong cinematic moment.

IMPORTANT RULES:
- Understand the existing characters, relationships, events and story details.
- Do not repeat scenes, twists or plot devices already present in the screenplay.
- Do not contradict established story facts.
- Avoid generic or predictable suggestions.
- Keep all three options genuinely different.
- Do not rewrite or change the user's screenplay.
- Give each option a title and a clear explanation.
- The writer has full creative control.

Respond in clear, well-organized text.
"""

    try:
        client = get_gemini_client()

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        if not response.text:
            return jsonify({
                "error": "AI returned an empty response. Please try again."
            }), 502

        return jsonify({
            "success": True,
            "ideas": response.text
        })

    except ValueError as error:
        return jsonify({"error": str(error)}), 500

    except Exception:
        app.logger.exception("Gemini scene generation failed")
        return jsonify({
            "error": "AI generation failed. Please try again."
        }), 500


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
