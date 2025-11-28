from app.repositories.base_repository import BaseRepository
from app.models.notification import Notification
from typing import List
from app import db
from datetime import datetime

class NotificationRepository(BaseRepository):
    def __init__(self):
        super().__init__(Notification)
    
    def get_user_notifications(self, user_id: str, limit: Optional[int] = None, unread_only: bool = False) -> List[Notification]:
        query = Notification.query.filter_by(user_id=user_id)
        if unread_only:
            query = query.filter_by(is_read=False)
        if limit:
            query = query.limit(limit)
        return query.order_by(Notification.created_at.desc()).all()
    
    def get_unread_count(self, user_id: str) -> int:
        return Notification.query.filter_by(user_id=user_id, is_read=False).count()
    
    def mark_all_as_read(self, user_id: str) -> int:
        count = Notification.query.filter_by(user_id=user_id, is_read=False).update(
            {'is_read': True, 'read_at': datetime.utcnow()}
        )
        db.session.commit()
        return count
    
    def create_notification(self, user_id: str, type: str, title: str, message: str, 
                           related_entity_type: str = None, related_entity_id: str = None) -> Notification:
        notification = Notification(
            user_id=user_id,
            type=type,
            title=title,
            message=message,
            related_entity_type=related_entity_type,
            related_entity_id=related_entity_id
        )
        db.session.add(notification)
        db.session.commit()
        return notification

