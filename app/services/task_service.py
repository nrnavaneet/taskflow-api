from app.repositories.task_repository import TaskRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.user_repository import UserRepository
from app.repositories.notification_repository import NotificationRepository
from app.models.task import Task
from app.models.activity_log import ActivityLog
from app import db
from typing import Optional, List, Dict
from app.utils.logger import get_logger
from datetime import datetime

logger = get_logger(__name__)

class TaskService:
    def __init__(self):
        self.task_repo = TaskRepository()
        self.project_repo = ProjectRepository()
        self.user_repo = UserRepository()
        self.notification_repo = NotificationRepository()
    
    def create_task(self, project_id: str, created_by: str, data: Dict) -> Task:
        # Verify project exists and user has access
        if not self.project_repo.is_member(project_id, created_by):
            raise PermissionError("User is not a member of this project")
        
        task = Task(
            title=data['title'],
            description=data.get('description'),
            project_id=project_id,
            created_by=created_by,
            assigned_to=data.get('assigned_to'),
            status=data.get('status', 'todo'),
            priority=data.get('priority', 'medium'),
            due_date=data.get('due_date'),
            estimated_hours=data.get('estimated_hours'),
            tags=','.join(data.get('tags', [])) if isinstance(data.get('tags'), list) else data.get('tags')
        )
        
        # Set position (last in project)
        max_position = db.session.query(db.func.max(Task.position)).filter_by(project_id=project_id).scalar() or 0
        task.position = max_position + 1
        
        try:
            task = self.task_repo.create(task)
            
            # Notify assignee if assigned
            if task.assigned_to:
                self.notification_repo.create_notification(
                    user_id=task.assigned_to,
                    type='task_assigned',
                    title=f'Task assigned: {task.title}',
                    message=f'You have been assigned to task "{task.title}"',
                    related_entity_type='task',
                    related_entity_id=task.id
                )
            
            # Log activity
            self._log_activity(project_id, created_by, 'created', 'task', task.id)
            
            logger.info(f"Task created: {task.id} in project {project_id}")
            return task
        except Exception as e:
            logger.error(f"Error creating task: {str(e)}")
            db.session.rollback()
            raise
    
    def update_task(self, task_id: str, user_id: str, data: Dict) -> Optional[Task]:
        task = self.task_repo.get_by_id(task_id)
        if not task:
            return None
        
        # Check permissions
        if not self.project_repo.is_member(task.project_id, user_id):
            raise PermissionError("User is not a member of this project")
        
        # Track changes
        changes = {}
        old_assigned_to = task.assigned_to
        
        allowed_fields = ['title', 'description', 'status', 'priority', 'due_date', 
                         'estimated_hours', 'actual_hours', 'assigned_to']
        for field in allowed_fields:
            if field in data:
                old_value = getattr(task, field)
                setattr(task, field, data[field])
                changes[field] = {'old': str(old_value), 'new': str(data[field])}
        
        # Handle status change to completed
        if 'status' in data and data['status'] == 'completed' and task.status != 'completed':
            task.completed_at = datetime.utcnow()
            changes['completed_at'] = {'old': None, 'new': str(task.completed_at)}
        
        # Handle assignment change
        if 'assigned_to' in data and data['assigned_to'] != old_assigned_to:
            if data['assigned_to']:
                self.notification_repo.create_notification(
                    user_id=data['assigned_to'],
                    type='task_assigned',
                    title=f'Task assigned: {task.title}',
                    message=f'You have been assigned to task "{task.title}"',
                    related_entity_type='task',
                    related_entity_id=task.id
                )
        
        try:
            task = self.task_repo.update(task)
            
            if changes:
                self._log_activity(task.project_id, user_id, 'updated', 'task', task_id, changes)
            
            logger.info(f"Task updated: {task_id}")
            return task
        except Exception as e:
            logger.error(f"Error updating task: {str(e)}")
            db.session.rollback()
            raise
    
    def delete_task(self, task_id: str, user_id: str) -> bool:
        task = self.task_repo.get_by_id(task_id)
        if not task:
            return False
        
        # Check permissions - only creator or project admin/owner can delete
        project = self.project_repo.get_by_id(task.project_id)
        if task.created_by != user_id and not self.project_repo.get_member_role(task.project_id, user_id) in ['owner', 'admin']:
            raise PermissionError("Insufficient permissions to delete task")
        
        try:
            self._log_activity(task.project_id, user_id, 'deleted', 'task', task_id)
            self.task_repo.delete(task)
            logger.info(f"Task deleted: {task_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting task: {str(e)}")
            db.session.rollback()
            raise
    
    def get_project_tasks(self, project_id: str, user_id: str, status: Optional[str] = None) -> List[Task]:
        if not self.project_repo.is_member(project_id, user_id):
            raise PermissionError("User is not a member of this project")
        
        if status:
            return self.task_repo.get_by_status(status, project_id)
        return self.task_repo.get_by_project(project_id)
    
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

