from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.repositories.project_repository import ProjectRepository
from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository
from app.utils.logger import get_logger

logger = get_logger(__name__)
search_bp = Blueprint('search', __name__)
project_repo = ProjectRepository()
task_repo = TaskRepository()
user_repo = UserRepository()

@search_bp.route('', methods=['GET'])
@jwt_required()
def search():
    try:
        user_id = get_jwt_identity()
        query = request.args.get('q', '')
        entity_type = request.args.get('type', 'all')  # all, projects, tasks, users
        limit = request.args.get('limit', type=int) or 20
        
        if not query:
            return jsonify({'error': 'Search query is required'}), 400
        
        results = {
            'query': query,
            'results': {}
        }
        
        if entity_type in ['all', 'projects']:
            projects = project_repo.search(query, user_id, limit)
            results['results']['projects'] = [p.to_dict() for p in projects]
        
        if entity_type in ['all', 'tasks']:
            # Get user's projects first
            user_projects = project_repo.get_user_projects(user_id)
            project_ids = [p.id for p in user_projects]
            
            tasks = []
            for project_id in project_ids:
                project_tasks = task_repo.search(query, project_id, limit)
                tasks.extend(project_tasks)
            
            results['results']['tasks'] = [t.to_dict() for t in tasks[:limit]]
        
        if entity_type in ['all', 'users']:
            users = user_repo.search(query, limit)
            results['results']['users'] = [u.to_dict(include_sensitive=False) for u in users]
        
        return jsonify(results), 200
    except Exception as e:
        logger.error(f"Error searching: {str(e)}")
        return jsonify({'error': 'Search failed'}), 500

