from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.utils.analytics import AnalyticsService
from app.utils.logger import get_logger

logger = get_logger(__name__)
analytics_bp = Blueprint('analytics', __name__)
analytics_service = AnalyticsService()

@analytics_bp.route('/projects/<project_id>/stats', methods=['GET'])
@jwt_required()
def get_project_stats(project_id):
    """Get project statistics"""
    try:
        # TODO: Add permission check
        stats = analytics_service.get_project_stats(project_id)
        return jsonify(stats), 200
    except Exception as e:
        logger.error(f"Error getting project stats: {str(e)}")
        return jsonify({'error': 'Failed to get stats'}), 500

@analytics_bp.route('/users/me/productivity', methods=['GET'])
@jwt_required()
def get_user_productivity():
    """Get current user's productivity metrics"""
    try:
        user_id = get_jwt_identity()
        days = request.args.get('days', type=int) or 30
        stats = analytics_service.get_user_productivity(user_id, days)
        return jsonify(stats), 200
    except Exception as e:
        logger.error(f"Error getting productivity stats: {str(e)}")
        return jsonify({'error': 'Failed to get productivity stats'}), 500

