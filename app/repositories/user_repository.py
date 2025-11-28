from app.repositories.base_repository import BaseRepository
from app.models.user import User
from typing import Optional, List
from app import db

class UserRepository(BaseRepository):
    def __init__(self):
        super().__init__(User)
    
    def get_by_email(self, email: str) -> Optional[User]:
        return User.query.filter_by(email=email).first()
    
    def get_by_username(self, username: str) -> Optional[User]:
        return User.query.filter_by(username=username).first()
    
    def search(self, query: str, limit: int = 20) -> List[User]:
        search_term = f"%{query}%"
        return User.query.filter(
            db.or_(
                User.username.ilike(search_term),
                User.email.ilike(search_term),
                User.first_name.ilike(search_term),
                User.last_name.ilike(search_term)
            )
        ).limit(limit).all()
    
    def get_active_users(self, limit: Optional[int] = None) -> List[User]:
        query = User.query.filter_by(is_active=True)
        if limit:
            query = query.limit(limit)
        return query.all()
    
    def get_by_ids(self, user_ids: List[str]) -> List[User]:
        return User.query.filter(User.id.in_(user_ids)).all()

