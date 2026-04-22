from flask import jsonify
from werkzeug.exceptions import HTTPException
from config import logger

def register_middleware(app):
    @app.errorhandler(Exception)
    def handle_exception(e):
        # Pass through HTTP errors
        if isinstance(e, HTTPException):
            return jsonify(error=str(e)), e.code

        # Log full exception
        logger.exception("Unhandled Exception:")
        
        # Return nice JSON response instead of HTML crash page
        return jsonify(
            error="Internal Server Error",
            message=str(e),
            status=500
        ), 500
