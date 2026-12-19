from app.db import get_db

def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
    }


def create_recipe_service(data, user_id):

    db = get_db() # data access layer

    cur = db.execute( # data access layer: INSERT
        "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
        " VALUES (?, ?, ?, ?, ?)",
        (
            data["title"],     #business logic layer
            data["ingredients"],
            data.get("instructions", ""),
            1 if data.get("is_public", True) else 0, # business rule/flag
            user_id,  # still from the JWT, just via g.user_id now
        ),
    )
    db.commit() #data access layer: commit transaction

    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()# data access: SELECT
    
    return recipe_to_dict(row)  