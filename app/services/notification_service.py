from app.repositories.notification_repository import NotificationRepository
from app.models.notification import Notification
from typing import List
from app.utils.logger import get_logger

logger = get_logger(__name__)

class NotificationService:
    def __init__(self):
        self.notification_repo = NotificationRepository()
    
    def get_user_notifications(self, user_id: str, limit: int = 20, unread_only: bool = False) -> List[Notification]:
        return self.notification_repo.get_user_notifications(user_id, limit, unread_only)
    
    def mark_as_read(self, notification_id: str, user_id: str) -> bool:
        notification = self.notification_repo.get_by_id(notification_id)
        if not notification or notification.user_id != user_id:
            return False
        
        notification.mark_as_read()
        logger.info(f"Notification marked as read: {notification_id}")
        return True
    
    def mark_all_as_read(self, user_id: str) -> int:
        count = self.notification_repo.mark_all_as_read(user_id)
        logger.info(f"Marked {count} notifications as read for user: {user_id}")
        return count
    
    def get_unread_count(self, user_id: str) -> int:
        return self.notification_repo.get_unread_count(user_id)

