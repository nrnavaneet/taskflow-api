from app.repositories.project_repository import ProjectRepository
from app.repositories.user_repository import UserRepository
from app.repositories.notification_repository import NotificationRepository
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.activity_log import ActivityLog
from app import db
from typing import Optional, List, Dict
from app.utils.logger import get_logger
from datetime import datetime

logger = get_logger(__name__)

class ProjectService:
    def __init__(self):
        self.project_repo = ProjectRepository()
        self.user_repo = UserRepository()
        self.notification_repo = NotificationRepository()
    
    def create_project(self, owner_id: str, data: Dict) -> Project:
        # Verify owner exists
        owner = self.user_repo.get_by_id(owner_id)
        if not owner:
            raise ValueError("Owner not found")
        
        project = Project(
            name=data['name'],
            description=data.get('description'),
            owner_id=owner_id,
            team_id=data.get('team_id'),
            status=data.get('status', 'active'),
            start_date=data.get('start_date'),
            end_date=data.get('end_date'),
            budget=data.get('budget')
        )
        
        try:
            project = self.project_repo.create(project)
            
            # Add owner as project member
            member = ProjectMember(
                project_id=project.id,
                user_id=owner_id,
                role='owner'
            )
            db.session.add(member)
            db.session.commit()
            
            # Log activity
            self._log_activity(project.id, owner_id, 'created', 'project', project.id)
            
            logger.info(f"Project created: {project.id} by {owner_id}")
            return project
        except Exception as e:
            logger.error(f"Error creating project: {str(e)}")
            db.session.rollback()
            raise
    
    def update_project(self, project_id: str, user_id: str, data: Dict) -> Optional[Project]:
        project = self.project_repo.get_by_id(project_id)
        if not project:
            return None
        
        # Check permissions
        if not self._can_edit_project(project, user_id):
            raise PermissionError("Insufficient permissions to edit project")
        
        # Track changes for activity log
        changes = {}
        allowed_fields = ['name', 'description', 'status', 'start_date', 'end_date', 'budget', 'team_id']
        for field in allowed_fields:
            if field in data:
                old_value = getattr(project, field)
                setattr(project, field, data[field])
                changes[field] = {'old': str(old_value), 'new': str(data[field])}
        
        try:
            project = self.project_repo.update(project)
            
            if changes:
                self._log_activity(project_id, user_id, 'updated', 'project', project_id, changes)
            
            logger.info(f"Project updated: {project_id}")
            return project
        except Exception as e:
            logger.error(f"Error updating project: {str(e)}")
            db.session.rollback()
            raise
    
    def delete_project(self, project_id: str, user_id: str) -> bool:
        project = self.project_repo.get_by_id(project_id)
        if not project:
            return False
        
        # Only owner can delete
        if project.owner_id != user_id:
            raise PermissionError("Only project owner can delete project")
        
        try:
            # Log activity before deletion
            self._log_activity(project_id, user_id, 'deleted', 'project', project_id)
            
            self.project_repo.delete(project)
            logger.info(f"Project deleted: {project_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting project: {str(e)}")
            db.session.rollback()
            raise
    
    def add_member(self, project_id: str, user_id: str, added_by: str, role: str = 'member') -> Optional[ProjectMember]:
        project = self.project_repo.get_by_id(project_id)
        if not project:
            return None
        
        # Check permissions
        if not self._can_manage_members(project, added_by):
            raise PermissionError("Insufficient permissions to add members")
        
        # Check if user exists
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        # Check if already a member
        existing = ProjectMember.query.filter_by(project_id=project_id, user_id=user_id).first()
        if existing:
            raise ValueError("User is already a project member")
        
        member = ProjectMember(
            project_id=project_id,
            user_id=user_id,
            role=role
        )
        
        try:
            db.session.add(member)
            db.session.commit()
            
            # Notify user
            self.notification_repo.create_notification(
                user_id=user_id,
                type='project_member_added',
                title=f'Added to project: {project.name}',
                message=f'You have been added to the project "{project.name}"',
                related_entity_type='project',
                related_entity_id=project_id
            )
            
            self._log_activity(project_id, added_by, 'member_added', 'project', project_id, {'user_id': user_id})
            
            logger.info(f"Member added to project {project_id}: {user_id}")
            return member
        except Exception as e:
            logger.error(f"Error adding member: {str(e)}")
            db.session.rollback()
            raise
    
    def remove_member(self, project_id: str, user_id: str, removed_by: str) -> bool:
        project = self.project_repo.get_by_id(project_id)
        if not project:
            return False
        
        # Check permissions
        if not self._can_manage_members(project, removed_by):
            raise PermissionError("Insufficient permissions to remove members")
        
        # Can't remove owner
        if project.owner_id == user_id:
            raise ValueError("Cannot remove project owner")
        
        member = ProjectMember.query.filter_by(project_id=project_id, user_id=user_id).first()
        if not member:
            return False
        
        try:
            db.session.delete(member)
            db.session.commit()
            
            self._log_activity(project_id, removed_by, 'member_removed', 'project', project_id, {'user_id': user_id})
            
            logger.info(f"Member removed from project {project_id}: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error removing member: {str(e)}")
            db.session.rollback()
            raise
    
    def get_user_projects(self, user_id: str, limit: Optional[int] = None) -> List[Project]:
        return self.project_repo.get_user_projects(user_id, limit)
    
    def _can_edit_project(self, project: Project, user_id: str) -> bool:
        if project.owner_id == user_id:
            return True
        role = self.project_repo.get_member_role(project.id, user_id)
        return role in ['owner', 'admin']
    
    def _can_manage_members(self, project: Project, user_id: str) -> bool:
        if project.owner_id == user_id:
            return True
        role = self.project_repo.get_member_role(project.id, user_id)
        return role in ['owner', 'admin']
    
    def _log_activity(self, project_id: str, user_id: str, action: str, entity_type: str, 
                     entity_id: str, changes: Dict = None):
        log = ActivityLog(
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            project_id=project_id
        )
        if changes:
            log.set_changes(changes)
        db.session.add(log)
        db.session.commit()

