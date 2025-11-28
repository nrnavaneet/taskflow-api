from app import db
from datetime import datetime
import uuid

class Task(db.Model):
    __tablename__ = 'tasks'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = db.Column(db.String(255), nullable=False, index=True)
    description = db.Column(db.Text)
    status = db.Column(db.String(50), default='todo', nullable=False, index=True)
    priority = db.Column(db.String(20), default='medium', nullable=False, index=True)
    project_id = db.Column(db.String(36), db.ForeignKey('projects.id'), nullable=False, index=True)
    created_by = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False, index=True)
    assigned_to = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=True, index=True)
    due_date = db.Column(db.DateTime, nullable=True, index=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    estimated_hours = db.Column(db.Numeric(5, 2))
    actual_hours = db.Column(db.Numeric(5, 2))
    position = db.Column(db.Integer, default=0)  # For ordering within project
    tags = db.Column(db.String(500))  # Comma-separated tags
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    comments = db.relationship('Comment', backref='task', lazy='dynamic', cascade='all, delete-orphan')
    attachments = db.relationship('Attachment', backref='task', lazy='dynamic')
    activity_logs = db.relationship('ActivityLog', backref='task', lazy='dynamic')
    
    def to_dict(self, include_comments=False, include_attachments=False):
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'project_id': self.project_id,
            'created_by': self.created_by,
            'assigned_to': self.assigned_to,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'estimated_hours': float(self.estimated_hours) if self.estimated_hours else None,
            'actual_hours': float(self.actual_hours) if self.actual_hours else None,
            'position': self.position,
            'tags': self.tags.split(',') if self.tags else [],
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
        
        if include_comments:
            from app.models.comment import Comment
            data['comments'] = [comment.to_dict() for comment in self.comments.order_by(Comment.created_at)]
        
        if include_attachments:
            data['attachments'] = [attachment.to_dict() for attachment in self.attachments]
        
        return data
    
    def __repr__(self):
        return f'<Task {self.title}>'

