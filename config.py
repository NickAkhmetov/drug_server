import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

SERVER_ROOT = os.path.dirname(os.path.abspath(__file__))


class Config(object):
    # Directory paths - can be overridden via environment variables
    FRONT_ROOT = os.path.join(SERVER_ROOT, os.getenv("FRONTEND_BUILD_DIR", "build"))
    DATA_FOLDER = os.path.join(SERVER_ROOT, os.getenv("DATA_DIR", "data"))
    STATIC_FOLDER = os.path.join(SERVER_ROOT, os.getenv("STATIC_DIR", "build/static"))

    # Application settings
    GNN = "attention"
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"

    # Neo4j Database Configuration
    NEO4J_URI = os.getenv("NEO4J_URI", "neo4j://localhost:7687")
    NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
    NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "")
    NEO4J_DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")

    # Database Query Limits
    DB_ROOT_CHILDREN_LIMIT = int(os.getenv("DB_ROOT_CHILDREN_LIMIT", "500"))
    DB_HOP1_CHILDREN_LIMIT = int(os.getenv("DB_HOP1_CHILDREN_LIMIT", "50"))
    DB_TOP_N_PREDICTIONS = int(os.getenv("DB_TOP_N_PREDICTIONS", "20"))

    # API Configuration
    DEFAULT_QUERY_TOP_K = int(os.getenv("DEFAULT_QUERY_TOP_K", "20"))

    # AWS Configuration (optional)
    AWS_REGION = os.getenv("AWS_REGION", "us-east-2")
    S3_BUCKET = os.getenv("S3_BUCKET", "")
    S3_PREFIX = os.getenv("S3_PREFIX", "")


class ProductionConfig(Config):
    DEBUG = False


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    DEBUG = True
