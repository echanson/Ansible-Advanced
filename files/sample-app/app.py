"""
Minimal Flask application for the Ansible exercise.
Place in your GitHub repository (app_git_repo).
"""
import os

from flask import Flask, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev")


@app.route("/")
def index():
    return jsonify({"status": "ok", "message": "Flask web application"})


@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
