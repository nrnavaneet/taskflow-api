from app.repositories.user_repository import UserRepository
from app.models.user import User
from app import db
from typing import Optional, List, Dict
from app.utils.logger import get_logger

logger = get_logger(__name__)

class UserService:
    def __init__(self):
        self.user_repo = UserRepository()
    
    def get_user(self, user_id: str) -> Optional[User]:
        return self.user_repo.get_by_id(user_id)
    
    def update_user(self, user_id: str, data: Dict) -> Optional[User]:
        user = self.user_repo.get_by_id(user_id)
        if not user:
            return None
        
        # Update allowed fields
        allowed_fields = ['first_name', 'last_name', 'avatar_url']
        for field in allowed_fields:
            if field in data:
                setattr(user, field, data[field])
        
        try:
            user = self.user_repo.update(user)
            logger.info(f"User updated: {user_id}")
            return user
        except Exception as e:
            logger.error(f"Error updating user: {str(e)}")
            db.session.rollback()
            raise
    
    def change_password(self, user_id: str, old_password: str, new_password: str) -> bool:
        user = self.user_repo.get_by_id(user_id)
        if not user:
            return False
        
        if not user.check_password(old_password):
            raise ValueError("Current password is incorrect")
        
        user.set_password(new_password)
        try:
            self.user_repo.update(user)
            logger.info(f"Password changed for user: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error changing password: {str(e)}")
            db.session.rollback()
            raise
    
    def deactivate_user(self, user_id: str) -> bool:
        user = self.user_repo.get_by_id(user_id)
        if not user:
            return False
        
        user.is_active = False
        try:
            self.user_repo.update(user)
            logger.info(f"User deactivated: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error deactivating user: {str(e)}")
            db.session.rollback()
            raise
    
    def search_users(self, query: str, limit: int = 20) -> List[User]:
        return self.user_repo.search(query, limit)
    
    def get_user_stats(self, user_id: str) -> Dict:
        user = self.user_repo.get_by_id(user_id)
        if not user:
            return {}
        
        from app.repositories.task_repository import TaskRepository
        from app.repositories.project_repository import ProjectRepository
        
        task_repo = TaskRepository()
        project_repo = ProjectRepository()
        
        return {
            'owned_projects': project_repo.get_by_owner(user_id).__len__(),
            'assigned_tasks': task_repo.get_by_assignee(user_id).__len__(),
            'created_tasks': task_repo.get_by_creator(user_id).__len__(),
        }

