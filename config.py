import os

class Config:
    TOKEN_LIFETIME_SECONDS = 3600  # Default token lifetime of 1 hour
    
    value = os.environ.get("JWT_SECRET")
    if not value:
        raise RuntimeError("JWT_SECRET environment variable is required but missing")
    JWT_SECRET = value
    
    pass

class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE = "recipes.db"
    

class TestingConfig(Config):
    DEBUG = False
    DATABASE = "recipes-test.db"
    TOKEN_LIFETIME_SECONDS = 10
    

class ProductionConfig(Config):
    DEBUG = False          
    DATABASE = "recipes-prod.db"

