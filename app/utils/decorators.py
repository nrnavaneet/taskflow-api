from functools import wraps
from flask import jsonify
from app.utils.logger import get_logger

logger = get_logger(__name__)

def handle_exceptions(f):
    """Decorator to handle exceptions in route handlers"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except ValueError as e:
            logger.warning(f"ValueError in {f.__name__}: {str(e)}")
            return jsonify({'error': str(e)}), 400
        except PermissionError as e:
            logger.warning(f"PermissionError in {f.__name__}: {str(e)}")
            return jsonify({'error': str(e)}), 403
        except Exception as e:
            logger.error(f"Exception in {f.__name__}: {str(e)}", exc_info=True)
            return jsonify({'error': 'An unexpected error occurred'}), 500
    return decorated_function

def cache_result(cache_key_func):
    """
    Decorator to cache function results.
    TODO: Implement actual caching
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # TODO: Check cache
            # TODO: Store result in cache
            return f(*args, **kwargs)
        return decorated_function
    return decorator

