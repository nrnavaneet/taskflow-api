from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.repositories.team_repository import TeamRepository
from app.repositories.user_repository import UserRepository
from app.models.team import Team, TeamMember
from app import db
from app.utils.logger import get_logger

logger = get_logger(__name__)
teams_bp = Blueprint('teams', __name__)
team_repo = TeamRepository()
user_repo = UserRepository()

@teams_bp.route('', methods=['GET'])
@jwt_required()
def get_teams():
    try:
        user_id = get_jwt_identity()
        teams = team_repo.get_user_teams(user_id)
        return jsonify([t.to_dict() for t in teams]), 200
    except Exception as e:
        logger.error(f"Error getting teams: {str(e)}")
        return jsonify({'error': 'Failed to get teams'}), 500

@teams_bp.route('', methods=['POST'])
@jwt_required()
def create_team():
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or not data.get('name'):
            return jsonify({'error': 'Team name is required'}), 400
        
        team = Team(
            name=data['name'],
            description=data.get('description'),
            owner_id=user_id
        )
        
        team = team_repo.create(team)
        
        # Add owner as member
        member = TeamMember(team_id=team.id, user_id=user_id, role='owner')
        db.session.add(member)
        db.session.commit()
        
        return jsonify(team.to_dict(include_members=True)), 201
    except Exception as e:
        logger.error(f"Error creating team: {str(e)}")
        return jsonify({'error': 'Failed to create team'}), 500

@teams_bp.route('/<team_id>', methods=['GET'])
@jwt_required()
def get_team(team_id):
    try:
        user_id = get_jwt_identity()
        team = team_repo.get_by_id(team_id)
        
        if not team:
            return jsonify({'error': 'Team not found'}), 404
        
        if not team_repo.is_member(team_id, user_id):
            return jsonify({'error': 'Access denied'}), 403
        
        return jsonify(team.to_dict(include_members=True)), 200
    except Exception as e:
        logger.error(f"Error getting team: {str(e)}")
        return jsonify({'error': 'Failed to get team'}), 500

@teams_bp.route('/<team_id>/members', methods=['POST'])
@jwt_required()
def add_member(team_id):
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or not data.get('user_id'):
            return jsonify({'error': 'User ID is required'}), 400
        
        # Check permissions
        role = team_repo.get_member_role(team_id, user_id)
        if role not in ['owner', 'admin']:
            return jsonify({'error': 'Insufficient permissions'}), 403
        
        member = team_repo.add_member(team_id, data['user_id'], data.get('role', 'member'))
        
        return jsonify(member.to_dict()), 201
    except Exception as e:
        logger.error(f"Error adding member: {str(e)}")
        return jsonify({'error': 'Failed to add member'}), 500

