from app.repositories.base_repository import BaseRepository
from app.models.task import Task
from typing import Optional, List
from app import db
from sqlalchemy import or_, and_
from datetime import datetime

class TaskRepository(BaseRepository):
    def __init__(self):
        super().__init__(Task)
    
    def get_by_project(self, project_id: str, limit: Optional[int] = None) -> List[Task]:
        query = Task.query.filter_by(project_id=project_id)
        if limit:
            query = query.limit(limit)
        return query.order_by(Task.position, Task.created_at).all()
    
    def get_by_assignee(self, user_id: str, limit: Optional[int] = None) -> List[Task]:
        query = Task.query.filter_by(assigned_to=user_id)
        if limit:
            query = query.limit(limit)
        return query.order_by(Task.due_date, Task.created_at).all()
    
    def get_by_creator(self, user_id: str, limit: Optional[int] = None) -> List[Task]:
        query = Task.query.filter_by(created_by=user_id)
        if limit:
            query = query.limit(limit)
        return query.order_by(Task.created_at.desc()).all()
    
    def get_by_status(self, status: str, project_id: Optional[str] = None, limit: Optional[int] = None) -> List[Task]:
        query = Task.query.filter_by(status=status)
        if project_id:
            query = query.filter_by(project_id=project_id)
        if limit:
            query = query.limit(limit)
        return query.all()
    
    def get_by_priority(self, priority: str, project_id: Optional[str] = None) -> List[Task]:
        query = Task.query.filter_by(priority=priority)
        if project_id:
            query = query.filter_by(project_id=project_id)
        return query.all()
    
    def get_overdue_tasks(self, user_id: Optional[str] = None) -> List[Task]:
        now = datetime.utcnow()
        query = Task.query.filter(
            and_(
                Task.due_date < now,
                Task.status != 'completed'
            )
        )
        if user_id:
            query = query.filter_by(assigned_to=user_id)
        return query.all()
    
    def get_upcoming_tasks(self, days: int = 7, user_id: Optional[str] = None) -> List[Task]:
        now = datetime.utcnow()
        future = datetime.utcnow().replace(day=now.day + days)
        query = Task.query.filter(
            and_(
                Task.due_date >= now,
                Task.due_date <= future,
                Task.status != 'completed'
            )
        )
        if user_id:
            query = query.filter_by(assigned_to=user_id)
        return query.all()
    
    def search(self, query: str, project_id: Optional[str] = None, limit: int = 20) -> List[Task]:
        search_term = f"%{query}%"
        base_query = Task.query.filter(
            or_(
                Task.title.ilike(search_term),
                Task.description.ilike(search_term),
                Task.tags.ilike(search_term)
            )
        )
        if project_id:
            base_query = base_query.filter_by(project_id=project_id)
        return base_query.limit(limit).all()
    
    def get_project_task_count(self, project_id: str) -> int:
        return Task.query.filter_by(project_id=project_id).count()
    
    def get_project_completed_task_count(self, project_id: str) -> int:
        return Task.query.filter_by(project_id=project_id, status='completed').count()

