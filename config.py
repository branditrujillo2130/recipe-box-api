class Config:
    TOKEN_LIFETIME_SECONDS = 3600  # Default token lifetime of 1 hour
    pass

class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE = "recipes.db"
    JWT_SECRET = "dev-secret-key"  # Development secret key,

class TestingConfig(Config):
    DEBUG = False
    DATABASE = "recipes-test.db"
    TOKEN_LIFETIME_SECONDS = 10
    JWT_SECRET = "test-secret-key"  # Testing secret key

class ProductionConfig(Config):
    DEBUG = False          
    DATABASE = "recipes-prod.db"
    JWT_SECRET = "prod-secret-key"  # Production secret key
