



from flask import Flask, render_template, request, jsonify
from database import initialize_database, create_project, get_projects

app = Flask(__name__)

initialize_database()

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return {"status": "SCRIPTMATE AI is running"}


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


if __name__ == "__main__":
    app.run(debug=True)
