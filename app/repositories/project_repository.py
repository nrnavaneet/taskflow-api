from app.repositories.base_repository import BaseRepository
from app.models.project import Project
from app.models.project_member import ProjectMember
from typing import Optional, List
from app import db
from sqlalchemy import or_, and_

class ProjectRepository(BaseRepository):
    def __init__(self):
        super().__init__(Project)
    
    def get_by_owner(self, owner_id: str, limit: Optional[int] = None) -> List[Project]:
        query = Project.query.filter_by(owner_id=owner_id)
        if limit:
            query = query.limit(limit)
        return query.order_by(Project.created_at.desc()).all()
    
    def get_user_projects(self, user_id: str, limit: Optional[int] = None) -> List[Project]:
        # Projects where user is owner or member
        query = Project.query.filter(
            or_(
                Project.owner_id == user_id,
                Project.id.in_(
                    db.session.query(ProjectMember.project_id).filter_by(user_id=user_id)
                )
            )
        )
        if limit:
            query = query.limit(limit)
        return query.order_by(Project.created_at.desc()).all()
    
    def get_by_team(self, team_id: str) -> List[Project]:
        return Project.query.filter_by(team_id=team_id).all()
    
    def get_by_status(self, status: str, limit: Optional[int] = None) -> List[Project]:
        query = Project.query.filter_by(status=status)
        if limit:
            query = query.limit(limit)
        return query.all()
    
    def search(self, query: str, user_id: Optional[str] = None, limit: int = 20) -> List[Project]:
        search_term = f"%{query}%"
        base_query = Project.query.filter(
            or_(
                Project.name.ilike(search_term),
                Project.description.ilike(search_term)
            )
        )
        
        if user_id:
            base_query = base_query.filter(
                or_(
                    Project.owner_id == user_id,
                    Project.id.in_(
                        db.session.query(ProjectMember.project_id).filter_by(user_id=user_id)
                    )
                )
            )
        
        return base_query.limit(limit).all()
    
    def is_member(self, project_id: str, user_id: str) -> bool:
        project = self.get_by_id(project_id)
        if not project:
            return False
        if project.owner_id == user_id:
            return True
        return ProjectMember.query.filter_by(project_id=project_id, user_id=user_id).first() is not None
    
    def get_member_role(self, project_id: str, user_id: str) -> Optional[str]:
        project = self.get_by_id(project_id)
        if not project:
            return None
        if project.owner_id == user_id:
            return 'owner'
        member = ProjectMember.query.filter_by(project_id=project_id, user_id=user_id).first()
        return member.role if member else None

