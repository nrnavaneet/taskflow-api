from app.repositories.base_repository import BaseRepository
from app.models.activity_log import ActivityLog
from typing import List, Optional
from app import db
from datetime import datetime, timedelta

class ActivityRepository(BaseRepository):
    def __init__(self):
        super().__init__(ActivityLog)
    
    def get_by_project(self, project_id: str, limit: Optional[int] = None) -> List[ActivityLog]:
        query = ActivityLog.query.filter_by(project_id=project_id)
        if limit:
            query = query.limit(limit)
        return query.order_by(ActivityLog.created_at.desc()).all()
    
    def get_by_user(self, user_id: str, limit: Optional[int] = None) -> List[ActivityLog]:
        query = ActivityLog.query.filter_by(user_id=user_id)
        if limit:
            query = query.limit(limit)
        return query.order_by(ActivityLog.created_at.desc()).all()
    
    def get_recent_activity(self, days: int = 7, project_id: Optional[str] = None) -> List[ActivityLog]:
        """Get recent activity - TODO: Optimize query with proper indexing"""
        cutoff = datetime.utcnow() - timedelta(days=days)
        query = ActivityLog.query.filter(ActivityLog.created_at >= cutoff)
        
        if project_id:
            query = query.filter_by(project_id=project_id)
        
        return query.order_by(ActivityLog.created_at.desc()).all()
    
    def get_by_entity(self, entity_type: str, entity_id: str) -> List[ActivityLog]:
        """Get activity for a specific entity"""
        return ActivityLog.query.filter_by(
            entity_type=entity_type,
            entity_id=entity_id
        ).order_by(ActivityLog.created_at.desc()).all()

