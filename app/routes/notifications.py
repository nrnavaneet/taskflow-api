from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.notification_service import NotificationService
from app.utils.logger import get_logger

logger = get_logger(__name__)
notifications_bp = Blueprint('notifications', __name__)
notification_service = NotificationService()

@notifications_bp.route('', methods=['GET'])
@jwt_required()
def get_notifications():
    try:
        user_id = get_jwt_identity()
        unread_only = request.args.get('unread_only', 'false').lower() == 'true'
        limit = request.args.get('limit', type=int) or 20
        
        notifications = notification_service.get_user_notifications(user_id, limit, unread_only)
        
        return jsonify([n.to_dict() for n in notifications]), 200
    except Exception as e:
        logger.error(f"Error getting notifications: {str(e)}")
        return jsonify({'error': 'Failed to get notifications'}), 500

@notifications_bp.route('/unread-count', methods=['GET'])
@jwt_required()
def get_unread_count():
    try:
        user_id = get_jwt_identity()
        count = notification_service.get_unread_count(user_id)
        return jsonify({'count': count}), 200
    except Exception as e:
        logger.error(f"Error getting unread count: {str(e)}")
        return jsonify({'error': 'Failed to get unread count'}), 500

@notifications_bp.route('/<notification_id>/read', methods=['POST'])
@jwt_required()
def mark_as_read(notification_id):
    try:
        user_id = get_jwt_identity()
        success = notification_service.mark_as_read(notification_id, user_id)
        
        if not success:
            return jsonify({'error': 'Notification not found'}), 404
        
        return jsonify({'message': 'Notification marked as read'}), 200
    except Exception as e:
        logger.error(f"Error marking notification as read: {str(e)}")
        return jsonify({'error': 'Failed to mark as read'}), 500

@notifications_bp.route('/read-all', methods=['POST'])
@jwt_required()
def mark_all_as_read():
    try:
        user_id = get_jwt_identity()
        count = notification_service.mark_all_as_read(user_id)
        return jsonify({'message': f'{count} notifications marked as read'}), 200
    except Exception as e:
        logger.error(f"Error marking all as read: {str(e)}")
        return jsonify({'error': 'Failed to mark all as read'}), 500

