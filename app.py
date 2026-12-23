


from flask import Flask, render_template
from database import initialize_database

app = Flask(__name__)

# Initialize the story database
initialize_database()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/health")
def health():
    return {"status": "SCRIPTMATE AI is running"}

if __name__ == "__main__":
    app.run(debug=True)
