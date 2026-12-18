from app import create_app

app = create_app("development")
print("DEV DEBUG:", app.config["DEBUG"])

app2 = create_app("production")
print("PROD DEBUG:", app2.config["DEBUG"])