import os
from flask import Flask, send_from_directory
from flask_cors import CORS
from api.middleware import register_middleware
from api.routes import api_bp
from config import FLASK_DEBUG, FLASK_PORT, SECRET_KEY, logger

def create_app():
    # Setup front-end static directory connection
    app = Flask(__name__, static_folder='static', static_url_path='/static')
    
    # Configuration
    app.config['SECRET_KEY'] = SECRET_KEY
    
    # Enable CORS
    CORS(app)
    
    # Register hooks & blueprints
    register_middleware(app)
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # Serve Frontend Interface
    @app.route('/')
    def serve_index():
        return app.send_static_file('index.html')

    return app

if __name__ == '__main__':
    app = create_app()
    logger.info(f"Starting Fluentify API on port {FLASK_PORT}...")
    app.run(host='0.0.0.0', port=FLASK_PORT, debug=FLASK_DEBUG)
