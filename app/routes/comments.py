from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.repositories.comment_repository import CommentRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.task_repository import TaskRepository
from app.models.comment import Comment
from app import db
from app.utils.logger import get_logger

logger = get_logger(__name__)
comments_bp = Blueprint('comments', __name__)
comment_repo = CommentRepository()
project_repo = ProjectRepository()
task_repo = TaskRepository()

@comments_bp.route('', methods=['POST'])
@jwt_required()
def create_comment():
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or not data.get('content'):
            return jsonify({'error': 'Content is required'}), 400
        
        # Verify access - must be member of project
        if data.get('task_id'):
            task = task_repo.get_by_id(data['task_id'])
            if not task:
                return jsonify({'error': 'Task not found'}), 404
            if not project_repo.is_member(task.project_id, user_id):
                return jsonify({'error': 'Access denied'}), 403
        elif data.get('project_id'):
            if not project_repo.is_member(data['project_id'], user_id):
                return jsonify({'error': 'Access denied'}), 403
        else:
            return jsonify({'error': 'Either task_id or project_id is required'}), 400
        
        comment = Comment(
            content=data['content'],
            author_id=user_id,
            task_id=data.get('task_id'),
            project_id=data.get('project_id'),
            parent_comment_id=data.get('parent_comment_id')
        )
        
        comment = comment_repo.create(comment)
        
        return jsonify(comment.to_dict(include_replies=True)), 201
    except Exception as e:
        logger.error(f"Error creating comment: {str(e)}")
        return jsonify({'error': 'Failed to create comment'}), 500

@comments_bp.route('/<comment_id>', methods=['GET'])
@jwt_required()
def get_comment(comment_id):
    try:
        comment = comment_repo.get_by_id(comment_id)
        
        if not comment:
            return jsonify({'error': 'Comment not found'}), 404
        
        return jsonify(comment.to_dict(include_replies=True)), 200
    except Exception as e:
        logger.error(f"Error getting comment: {str(e)}")
        return jsonify({'error': 'Failed to get comment'}), 500

@comments_bp.route('/<comment_id>', methods=['PUT'])
@jwt_required()
def update_comment(comment_id):
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        comment = comment_repo.get_by_id(comment_id)
        
        if not comment:
            return jsonify({'error': 'Comment not found'}), 404
        
        if comment.author_id != user_id:
            return jsonify({'error': 'You can only edit your own comments'}), 403
        
        if data.get('content'):
            comment.content = data['content']
            comment.is_edited = True
            from datetime import datetime
            comment.edited_at = datetime.utcnow()
        
        comment = comment_repo.update(comment)
        
        return jsonify(comment.to_dict()), 200
    except Exception as e:
        logger.error(f"Error updating comment: {str(e)}")
        return jsonify({'error': 'Failed to update comment'}), 500

@comments_bp.route('/<comment_id>', methods=['DELETE'])
@jwt_required()
def delete_comment(comment_id):
    try:
        user_id = get_jwt_identity()
        comment = comment_repo.get_by_id(comment_id)
        
        if not comment:
            return jsonify({'error': 'Comment not found'}), 404
        
        if comment.author_id != user_id:
            return jsonify({'error': 'You can only delete your own comments'}), 403
        
        comment_repo.delete(comment)
        
        return jsonify({'message': 'Comment deleted successfully'}), 200
    except Exception as e:
        logger.error(f"Error deleting comment: {str(e)}")
        return jsonify({'error': 'Failed to delete comment'}), 500

