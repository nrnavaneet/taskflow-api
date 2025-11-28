from app.repositories.base_repository import BaseRepository
from app.models.comment import Comment
from typing import Optional, List
from app import db

class CommentRepository(BaseRepository):
    def __init__(self):
        super().__init__(Comment)
    
    def get_by_task(self, task_id: str, limit: Optional[int] = None) -> List[Comment]:
        query = Comment.query.filter_by(task_id=task_id, parent_comment_id=None)
        if limit:
            query = query.limit(limit)
        return query.order_by(Comment.created_at).all()
    
    def get_by_project(self, project_id: str, limit: Optional[int] = None) -> List[Comment]:
        query = Comment.query.filter_by(project_id=project_id, parent_comment_id=None)
        if limit:
            query = query.limit(limit)
        return query.order_by(Comment.created_at.desc()).all()
    
    def get_by_author(self, user_id: str, limit: Optional[int] = None) -> List[Comment]:
        query = Comment.query.filter_by(author_id=user_id)
        if limit:
            query = query.limit(limit)
        return query.order_by(Comment.created_at.desc()).all()
    
    def get_replies(self, parent_comment_id: str) -> List[Comment]:
        return Comment.query.filter_by(parent_comment_id=parent_comment_id).order_by(Comment.created_at).all()
    
    def get_task_comment_count(self, task_id: str) -> int:
        return Comment.query.filter_by(task_id=task_id).count()

