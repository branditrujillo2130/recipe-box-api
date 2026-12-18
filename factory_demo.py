from app import create_app

app1 = create_app("first")
app2 = create_app("second")

print("app1 id:", id(app1))
print("app2 id:", id(app2))

print("app1 CONFIG_NAME:", app1.config.get("CONFIG_NAME"))
print("app2 CONFIG_NAME:", app2.config.get("CONFIG_NAME"))