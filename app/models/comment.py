from app import db
from datetime import datetime
import uuid

class Comment(db.Model):
    __tablename__ = 'comments'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    content = db.Column(db.Text, nullable=False)
    author_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False, index=True)
    task_id = db.Column(db.String(36), db.ForeignKey('tasks.id'), nullable=True, index=True)
    project_id = db.Column(db.String(36), db.ForeignKey('projects.id'), nullable=True, index=True)
    parent_comment_id = db.Column(db.String(36), db.ForeignKey('comments.id'), nullable=True)
    is_edited = db.Column(db.Boolean, default=False, nullable=False)
    edited_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    replies = db.relationship('Comment', backref=db.backref('parent_comment', remote_side=[id]), lazy='dynamic')
    
    def to_dict(self, include_replies=False):
        data = {
            'id': self.id,
            'content': self.content,
            'author_id': self.author_id,
            'task_id': self.task_id,
            'project_id': self.project_id,
            'parent_comment_id': self.parent_comment_id,
            'is_edited': self.is_edited,
            'edited_at': self.edited_at.isoformat() if self.edited_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        
        if include_replies:
            data['replies'] = [reply.to_dict() for reply in self.replies.order_by(Comment.created_at)]
        
        return data
    
    def __repr__(self):
        return f'<Comment {self.id[:8]}>'

