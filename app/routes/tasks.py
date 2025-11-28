from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.task_service import TaskService
from app.utils.logger import get_logger

logger = get_logger(__name__)
tasks_bp = Blueprint('tasks', __name__)
task_service = TaskService()

@tasks_bp.route('', methods=['GET'])
@jwt_required()
def get_tasks():
    try:
        user_id = get_jwt_identity()
        project_id = request.args.get('project_id')
        status = request.args.get('status')
        
        if project_id:
            tasks = task_service.get_project_tasks(project_id, user_id, status)
        else:
            # Get user's assigned tasks
            tasks = task_service.task_repo.get_by_assignee(user_id)
        
        return jsonify([t.to_dict() for t in tasks]), 200
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except Exception as e:
        logger.error(f"Error getting tasks: {str(e)}")
        return jsonify({'error': 'Failed to get tasks'}), 500

@tasks_bp.route('', methods=['POST'])
@jwt_required()
def create_task():
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or not data.get('title') or not data.get('project_id'):
            return jsonify({'error': 'Title and project_id are required'}), 400
        
        task = task_service.create_task(data['project_id'], user_id, data)
        
        return jsonify(task.to_dict()), 201
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except Exception as e:
        logger.error(f"Error creating task: {str(e)}")
        return jsonify({'error': 'Failed to create task'}), 500

@tasks_bp.route('/<task_id>', methods=['GET'])
@jwt_required()
def get_task(task_id):
    try:
        user_id = get_jwt_identity()
        task = task_service.task_repo.get_by_id(task_id)
        
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        # Check access
        if not task_service.project_repo.is_member(task.project_id, user_id):
            return jsonify({'error': 'Access denied'}), 403
        
        return jsonify(task.to_dict(include_comments=True, include_attachments=True)), 200
    except Exception as e:
        logger.error(f"Error getting task: {str(e)}")
        return jsonify({'error': 'Failed to get task'}), 500

@tasks_bp.route('/<task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        task = task_service.update_task(task_id, user_id, data)
        
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        return jsonify(task.to_dict()), 200
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except Exception as e:
        logger.error(f"Error updating task: {str(e)}")
        return jsonify({'error': 'Failed to update task'}), 500

@tasks_bp.route('/<task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    try:
        user_id = get_jwt_identity()
        success = task_service.delete_task(task_id, user_id)
        
        if not success:
            return jsonify({'error': 'Task not found'}), 404
        
        return jsonify({'message': 'Task deleted successfully'}), 200
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except Exception as e:
        logger.error(f"Error deleting task: {str(e)}")
        return jsonify({'error': 'Failed to delete task'}), 500

