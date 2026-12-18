# wsgi.py
#from app import app  # import the app object from the package

#New code to create the app using the factory function
from app import create_app

app = create_app("dev")