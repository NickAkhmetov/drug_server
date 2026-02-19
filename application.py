from vis import vis
from api import api
from config import Config, ProductionConfig, DevelopmentConfig, SERVER_ROOT
from utils import NumpyJSONProvider

from flask_cors import CORS
from flask import Flask, jsonify, g

import argparse
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

try:
    import simplejson as json
except ImportError:
    import json


def create_app(config=None):
    """Create and configure an instance of the Flask application."""
    app = Flask(__name__)
    app.json_provider_class = NumpyJSONProvider
    app.json = NumpyJSONProvider(app)
    CORS(app)

    # Load configuration based on environment
    env = os.getenv("FLASK_ENV", "development")
    if env == "production":
        app.config.from_object(ProductionConfig)
    elif env == "development":
        app.config.from_object(DevelopmentConfig)
    else:
        app.config.from_object(Config)

    # Override with any provided config
    if config:
        app.config.update(config)

    @app.teardown_appcontext
    def close_db(error):
        """Close database connection on app context teardown."""
        db = g.pop("db", None)
        if db is not None:
            db.close_session()

    @app.route("/config")
    def config_endpoint():
        """Return application configuration (for debugging)."""
        return jsonify([str(k) for k in list(app.config.items())])

    @app.route("/hello")
    def hello():
        """Health check endpoint."""
        return "hello world"

    app.register_blueprint(api, url_prefix="/api")
    app.register_blueprint(vis, url_prefix="/")

    return app


parser = argparse.ArgumentParser()
parser.add_argument(
    "--host", default=os.getenv("SERVER_HOST", "0.0.0.0"), help="Host on which to run the server"
)
parser.add_argument(
    "--port",
    default=int(os.getenv("SERVER_PORT", "5000")),
    type=int,
    help="Port on which to run the server",
)
parser.add_argument(
    "--debug",
    action="store_true",
    default=os.getenv("FLASK_DEBUG", "false").lower() == "true",
    help="If true, run Flask in debug mode",
)

_args, unknown = parser.parse_known_args()

# Set environment based on debug flag
if _args.debug:
    os.environ["FLASK_ENV"] = "development"

application = create_app(vars(_args))


if __name__ == "__main__":
    application.run(debug=_args.debug, host=_args.host, port=int(_args.port))
