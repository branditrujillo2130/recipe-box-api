"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

import sqlite3
import hashlib #added for password hashing
import os
import datetime
import token

from flask import Flask, g, jsonify, request
# Deleted for import hashlib 
# from werkzeug.security import generate_password_hash
import jwt #PyJWT library for generating and verifying JWT tokens

from dotenv import load_dotenv #NEW
load_dotenv() #New: load variables from .env file

DATABASE = "recipes.db"

app = Flask(__name__)

JWT_SECRET = os.environ.get("JWT_SECRET")
# app.config["PASSWORD_HASHING_METHOD"] = "pbkdf2:sha256"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
    }


@app.get("/")
def hello():
    return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})


@app.get("/recipes")
def list_recipes():
    rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
    return jsonify([recipe_to_dict(r) for r in rows])


@app.get("/recipes/<int:recipe_id>")
def get_recipe(recipe_id):
    db = get_db()
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?",
        (recipe_id,),
    ).fetchone()

    if row is None:
        return jsonify({"error": "recipe not found"}), 404

    # If public, anyone can read it
    if row["is_public"]:
        return jsonify(recipe_to_dict(row))

    # From here down: private recipe → require auth + ownership
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return jsonify({"error": "missing or invalid Authorization header"}), 401

    token = auth_header[len("Bearer "):].strip()

    try:
        decoded = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        user_id = int(decoded.get("sub"))
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "token has expired, please log in again"}), 401
    except jwt.PyJWTError:
        return jsonify({"error": "invalid token"}), 401

    if row["owner_id"] != user_id:
        return jsonify({"error": "you do not have permission to view this recipe"}), 403

    return jsonify(recipe_to_dict(row))


@app.post("/recipes")
def create_recipe():
    auth_header = request.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):
        return jsonify({"error": "missing or invalid Authorization header"}), 401

    token = auth_header[len("Bearer "):].strip()

    try:
        decoded = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        user_id = decoded.get("sub")
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "token has expired, please log in again"}), 401
    except jwt.PyJWTError:
        return jsonify({"error": "invalid token"}), 401
    # ↓ your existing code stays the same from here down
    data = request.get_json(silent=True)
    if not data or not data.get("title") or not data.get("ingredients"):
        return jsonify({"error": "title and ingredients are required"}), 400
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                data["title"],
                data["ingredients"],
                data.get("instructions", ""),
                1 if data.get("is_public", True) else 0,
                user_id  # comes from the decoded JWT
            ),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return jsonify(recipe_to_dict(row)), 201


@app.post("/register")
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

@app.post("/login")
def login():
    data = request.get_json(silent=True) or {}

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400

    db = get_db()
    row = db.execute(
            "SELECT id, username, password_hash, role FROM users WHERE username = ?",
        (username,),
    ).fetchone()

    # If no such user, don't say which part was wrong
    if row is None:
        return jsonify({"error": "invalid credentials"}), 401

    # Hash the submitted password the same way registration did
    candidate_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()

    if candidate_hash != row["password_hash"]:
        return jsonify({"error": "invalid credentials"}), 401

    # Success: create a JWT carrying the authenticated identity
    user_id = row["id"]
    username = row["username"]
    role = row["role"]

    # Expire token in 1 hour
    expiration = datetime.datetime.utcnow() + datetime.timedelta(hours=1)

    # Expire token in 10 seconds (for testing)
    # expiration = datetime.datetime.utcnow() + datetime.timedelta(seconds=10)

    payload = {
        "sub": str(user_id),          # subject must be a string
        "username": username,
        "role": role,
        "exp": expiration,
    }

    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")

    return jsonify(
        {
            "id": user_id,
            "username": username,
            "role": role,
            "token": token,
        }
    ), 200

@app.patch("/recipes/<int:recipe_id>")
def update_recipe(recipe_id):
    auth_header = request.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):
        return jsonify({"error": "missing or invalid Authorization header"}), 401

    token = auth_header[len("Bearer "):].strip()

    try:
        decoded = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        user_id = int(decoded.get("sub"))
        role = decoded.get("role")
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "token has expired, please log in again"}), 401
    except jwt.PyJWTError:
        return jsonify({"error": "invalid token"}), 401

    db = get_db()

    #  Ownership check
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?",
        (recipe_id,),
    ).fetchone()

    if row is None:
        return jsonify({"error": "recipe not found"}), 404

    if row["owner_id"] != user_id and role != "admin":
        return jsonify({"error": "you do not have permission to modify this recipe"}), 403

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400
    fields, values = [], []
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            fields.append(f"{column} = ?")
            values.append(data[column])
    if "is_public" in data:
        fields.append("is_public = ?")
        values.append(1 if data["is_public"] else 0)
    if not fields:
        return jsonify({"error": "nothing to update"}), 400
    values.append(recipe_id)
    
    try:
        cur = db.execute(
            f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    if cur.rowcount == 0:
        return jsonify({"error": "recipe not found"}), 404
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    return jsonify(recipe_to_dict(row))


@app.delete("/recipes/<int:recipe_id>")
def delete_recipe(recipe_id):
    auth_header = request.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):
        return jsonify({"error": "missing or invalid Authorization header"}), 401

    token = auth_header[len("Bearer "):].strip()

    try:
        decoded = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        user_id = int(decoded.get("sub"))
        role = decoded.get("role")
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "token has expired, please log in again"}), 401
    except jwt.PyJWTError:
        return jsonify({"error": "invalid token"}), 401

    db = get_db()

    #  Ownership check
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?",
        (recipe_id,),
    ).fetchone()

    if row is None:
        return jsonify({"error": "recipe not found"}), 404

    if row["owner_id"] != user_id and role != "admin":
        return jsonify({"error": "you do not have permission to delete this recipe"}), 403
    
    #  Only the owner gets here
    cur = db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()

    if cur.rowcount == 0:
        return jsonify({"error": "recipe not found"}), 404

    return "", 204


if __name__ == "__main__":
    app.run(debug=True, port=5001)
