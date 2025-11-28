from functools import wraps
from flask import request, jsonify
from app.utils.logger import get_logger
from datetime import datetime, timedelta
from collections import defaultdict

logger = get_logger(__name__)

# Simple in-memory rate limiter
# TODO: Replace with Redis-based rate limiter for production
# TODO: Make rate limits configurable
_rate_limit_store = defaultdict(list)

def rate_limit(max_requests: int = 100, window_seconds: int = 60):
    """
    Simple rate limiting decorator.
    TODO: This is a basic implementation - needs improvement for production
    TODO: Should use Redis for distributed systems
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Get client identifier
            client_id = request.remote_addr
            # TODO: Use user ID for authenticated requests
            
            now = datetime.utcnow()
            window_start = now - timedelta(seconds=window_seconds)
            
            # Clean old entries
            _rate_limit_store[client_id] = [
                timestamp for timestamp in _rate_limit_store[client_id]
                if timestamp > window_start
            ]
            
            # Check rate limit
            if len(_rate_limit_store[client_id]) >= max_requests:
                logger.warning(f"Rate limit exceeded for {client_id}")
                return jsonify({
                    'error': 'Rate limit exceeded',
                    'retry_after': window_seconds
                }), 429
            
            # Record request
            _rate_limit_store[client_id].append(now)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

