import hashlib
import sqlite3

from flask import Blueprint, request, jsonify
from app.db import get_db  # or your actual import


auth_bp = Blueprint("auth", __name__)

@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True)
    if not data or not data.get("username") or not data.get("password"):
        return jsonify({"error": "username and password are required"}), 400

    username = data["username"]
    password = data["password"]

    # Hash the password with SHA-256 and store the hex string
    password_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()

    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash),
            )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a user with that username already exists"}), 409

    # We never return the password or hash
    return (
        jsonify(
            {
                "id": cur.lastrowid,
                "username": username,
            }
        ),
        201,
    )