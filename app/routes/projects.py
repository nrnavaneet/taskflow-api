from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.project_service import ProjectService
from app.utils.logger import get_logger

logger = get_logger(__name__)
projects_bp = Blueprint('projects', __name__)
project_service = ProjectService()

@projects_bp.route('', methods=['GET'])
@jwt_required()
def get_projects():
    try:
        user_id = get_jwt_identity()
        limit = request.args.get('limit', type=int)
        projects = project_service.get_user_projects(user_id, limit)
        
        return jsonify([p.to_dict() for p in projects]), 200
    except Exception as e:
        logger.error(f"Error getting projects: {str(e)}")
        return jsonify({'error': 'Failed to get projects'}), 500

@projects_bp.route('', methods=['POST'])
@jwt_required()
def create_project():
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or not data.get('name'):
            return jsonify({'error': 'Project name is required'}), 400
        
        project = project_service.create_project(user_id, data)
        
        return jsonify(project.to_dict(include_members=True)), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error creating project: {str(e)}")
        return jsonify({'error': 'Failed to create project'}), 500

@projects_bp.route('/<project_id>', methods=['GET'])
@jwt_required()
def get_project(project_id):
    try:
        user_id = get_jwt_identity()
        project = project_service.project_repo.get_by_id(project_id)
        
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        # Check access
        if not project_service.project_repo.is_member(project_id, user_id):
            return jsonify({'error': 'Access denied'}), 403
        
        return jsonify(project.to_dict(include_members=True, include_stats=True)), 200
    except Exception as e:
        logger.error(f"Error getting project: {str(e)}")
        return jsonify({'error': 'Failed to get project'}), 500

@projects_bp.route('/<project_id>', methods=['PUT'])
@jwt_required()
def update_project(project_id):
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        project = project_service.update_project(project_id, user_id, data)
        
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        return jsonify(project.to_dict()), 200
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except Exception as e:
        logger.error(f"Error updating project: {str(e)}")
        return jsonify({'error': 'Failed to update project'}), 500

@projects_bp.route('/<project_id>', methods=['DELETE'])
@jwt_required()
def delete_project(project_id):
    try:
        user_id = get_jwt_identity()
        success = project_service.delete_project(project_id, user_id)
        
        if not success:
            return jsonify({'error': 'Project not found'}), 404
        
        return jsonify({'message': 'Project deleted successfully'}), 200
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except Exception as e:
        logger.error(f"Error deleting project: {str(e)}")
        return jsonify({'error': 'Failed to delete project'}), 500

@projects_bp.route('/<project_id>/members', methods=['POST'])
@jwt_required()
def add_member(project_id):
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or not data.get('user_id'):
            return jsonify({'error': 'User ID is required'}), 400
        
        member = project_service.add_member(
            project_id,
            data['user_id'],
            user_id,
            data.get('role', 'member')
        )
        
        if not member:
            return jsonify({'error': 'Project not found'}), 404
        
        return jsonify(member.to_dict()), 201
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error adding member: {str(e)}")
        return jsonify({'error': 'Failed to add member'}), 500

@projects_bp.route('/<project_id>/members/<member_id>', methods=['DELETE'])
@jwt_required()
def remove_member(project_id, member_id):
    try:
        user_id = get_jwt_identity()
        success = project_service.remove_member(project_id, member_id, user_id)
        
        if not success:
            return jsonify({'error': 'Member not found'}), 404
        
        return jsonify({'message': 'Member removed successfully'}), 200
    except PermissionError as e:
        return jsonify({'error': str(e)}), 403
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error removing member: {str(e)}")
        return jsonify({'error': 'Failed to remove member'}), 500

