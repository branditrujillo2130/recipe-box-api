## Current responsibilities in app.py

1. Auth: register, login, token expiry, admin/regular, password hashing
2. Recipes: recipe to dict, list/create/update/delete recipes
3. Database: SQLite connection and tables/models
4. Imports and basic configuration (Flask, tokens, dotenv, sqlite3, hashlib, os, datetime, etc.)
5. JWT / middleware: auth checks before each request, requiring a token
6. HTTP routes: Flask route functions that handle incoming requests and return JSON
7. Server startup: running the Flask app on port 5001

**Responsibility count: 7**

## Target package layout (plan)

recipe-box/
  wsgi.py
  config.py
  db.py
  auth/
    routes.py
    services.py
    data.py
  recipes/
    routes.py
    services.py
    data.py
  middleware.py

  ## Acceptance list

1. POST /register with new username and valid password
   - Expect 201 Created and JSON for the new user (or success message)
   - Expect 400 if required fields are missing
   - Expect 409 if username already exists

 2. POST /login with valid username and password
   - Expect 200 OK and JSON containing an access token
   - Expect 400 if required fields are missing
   - Expect 401 if credentials are wrong

3.  GET /recipes/<id> for a public recipe, no token
   - Expect 200 OK and JSON for that recipe
   - Expect 404 if recipe id does not exist

4.  GET /recipes/<id> for a private recipe with valid token of owner
   - Expect 200 OK and JSON for that recipe

5.  GET /recipes/<id> for a private recipe with no token / invalid token
   - Expect 401 and JSON error

6.  GET /recipes/<id> for a private recipe with valid token of different user
   - Expect 403 and JSON error 

7. POST /recipes with vaild token
   - Expect 400 if required fields are missing(title, ingredients)
   - Expect 409 if recipe already exists
   - Expect 201 OK and JSON for that recipe 

8. PATCH /recipes/<id> with valid token
   - Expect 403 for invaid user/admin 
   - Expect 400 for missing JSON recipe or no update
   - Expect 409 for repeat recipe 
   - Expect 404 for recipe not found
   - Expect 201 with JSON recipe update

9. DELETE /recipes/<id> with vaild token 
   - Expect 404 for recipe not found
   - Expect 403 for invaild user/admin during check
   - Expect 204 " " when deleted

**Acceptance-item count: 9**