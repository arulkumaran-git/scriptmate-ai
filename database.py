import sqlite3

def get_connection():
    connection = sqlite3.connect("scriptmate.db")
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS scenes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER NOT NULL,
        scene_number INTEGER,
        content TEXT NOT NULL,
        FOREIGN KEY(project_id) REFERENCES projects(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS characters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        description TEXT,
        FOREIGN KEY(project_id) REFERENCES projects(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS story_notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER NOT NULL,
        note TEXT NOT NULL,
        FOREIGN KEY(project_id) REFERENCES projects(id)
    )
    """)

    connection.commit()
    connection.close()

def create_project(title):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO projects (title) VALUES (?)",
        (title,)
    )

    project_id = cursor.lastrowid
    connection.commit()
    connection.close()

    return project_id


def get_projects():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id, title, created_at FROM projects ORDER BY id DESC"
    )

    projects = cursor.fetchall()
    connection.close()

    return projects

def save_scene(project_id, scene_number, content):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO scenes (project_id, scene_number, content)
        VALUES (?, ?, ?)
        """,
        (project_id, scene_number, content)
    )

    connection.commit()
    connection.close()


def get_scenes(project_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT scene_number, content
        FROM scenes
        WHERE project_id = ?
        ORDER BY scene_number
        """,
        (project_id,)
    )

    scenes = cursor.fetchall()
    connection.close()

    return scenes

def save_character(project_id, name, description):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO characters (project_id, name, description)
        VALUES (?, ?, ?)
        """,
        (project_id, name, description)
    )

    connection.commit()
    connection.close()


def get_characters(project_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT name, description
        FROM characters
        WHERE project_id = ?
        """,
        (project_id,)
    )

    characters = cursor.fetchall()
    connection.close()

    return characters

def save_story_note(project_id, note):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO story_notes (project_id, note)
        VALUES (?, ?)
        """,
        (project_id, note)
    )

    connection.commit()
    connection.close()


def get_story_notes(project_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT note
        FROM story_notes
        WHERE project_id = ?
        ORDER BY id
        """,
        (project_id,)
    )

    notes = cursor.fetchall()
    connection.close()

    return notes



