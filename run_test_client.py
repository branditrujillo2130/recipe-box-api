from app import create_app
from app.db import init_db

def main():
    print(">>> STARTING TEST CLIENT SCRIPT")
    app = create_app("testing")
    init_db(app)

    with app.test_client() as client:
        # 1) Register a new user
        register_resp = client.post(
            "/register",
            json={"username": "testuser1", "password": "secret123"},
        )
        print("REGISTER status:", register_resp.status_code)
        print("REGISTER body:", register_resp.get_json())

        # 2) Log in with the same user
        login_resp = client.post(
            "/login",
            json={"username": "testuser1", "password": "secret123"},
        )
        print("LOGIN status:", login_resp.status_code)
        print("LOGIN body:", login_resp.get_json())

if __name__ == "__main__":
    main()