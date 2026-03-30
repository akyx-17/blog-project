"""
Logging configuration for the Readit application.
Handles debug logging, error tracking, and access logs.
"""

import logging
import logging.handlers
import os
from datetime import datetime

# Create logs directory if it doesn't exist
LOGS_DIR = 'logs'
if not os.path.exists(LOGS_DIR):
    os.makedirs(LOGS_DIR)

# Define log file paths
ERROR_LOG = os.path.join(LOGS_DIR, 'errors.log')
ACCESS_LOG = os.path.join(LOGS_DIR, 'access.log')
DEBUG_LOG = os.path.join(LOGS_DIR, 'debug.log')

# Create formatters
detailed_formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

simple_formatter = logging.Formatter(
    '%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

def setup_logging(app):
    """Configure logging for the Flask application."""
    
    # Remove default Flask logger handlers
    app.logger.handlers.clear()
    
    # Set Flask app logger level
    app.logger.setLevel(logging.WARNING)
    
    # ── ERROR LOG ──
    error_handler = logging.handlers.RotatingFileHandler(
        ERROR_LOG, maxBytes=5242880, backupCount=5  # 5MB max, 5 backups
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(detailed_formatter)
    app.logger.addHandler(error_handler)
    
    # ── ACCESS LOG ──
    access_handler = logging.handlers.RotatingFileHandler(
        ACCESS_LOG, maxBytes=10485760, backupCount=10  # 10MB max, 10 backups
    )
    access_handler.setLevel(logging.INFO)
    access_handler.setFormatter(simple_formatter)
    
    # ── DEBUG LOG ──
    if app.debug or os.getenv('FLASK_ENV') == 'development':
        debug_handler = logging.handlers.RotatingFileHandler(
            DEBUG_LOG, maxBytes=5242880, backupCount=3
        )
        debug_handler.setLevel(logging.DEBUG)
        debug_handler.setFormatter(detailed_formatter)
        app.logger.addHandler(debug_handler)
    
    # ── CONSOLE HANDLER (for development) ──
    if app.debug:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.WARNING)
        console_handler.setFormatter(detailed_formatter)
        app.logger.addHandler(console_handler)
    
    # Log startup
    app.logger.info('=' * 60)
    app.logger.info(f'Application started at {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    app.logger.info(f'Environment: {os.getenv("FLASK_ENV", "production")}')
    app.logger.info(f'Debug mode: {app.debug}')
    app.logger.info('=' * 60)
    
    return app

def log_request_summary(app):
    """Log summary of each request."""
    from flask import request, g
    import time
    
    @app.before_request
    def start_timer():
        g.start_time = time.time()
    
    @app.after_request
    def log_request(response):
        if hasattr(g, 'start_time'):
            elapsed = time.time() - g.start_time
            app.logger.info(
                f'{request.method} {request.path} - '
                f'Status: {response.status_code} - '
                f'Time: {elapsed:.2f}s - '
                f'User: {request.remote_addr}'
            )
        return response
