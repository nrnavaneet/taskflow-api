from app.repositories.base_repository import BaseRepository
from app.models.team import Team, TeamMember
from typing import Optional, List
from app import db

class TeamRepository(BaseRepository):
    def __init__(self):
        super().__init__(Team)
    
    def get_by_owner(self, owner_id: str) -> List[Team]:
        return Team.query.filter_by(owner_id=owner_id).all()
    
    def get_user_teams(self, user_id: str) -> List[Team]:
        return Team.query.join(TeamMember).filter(TeamMember.user_id == user_id).all()
    
    def is_member(self, team_id: str, user_id: str) -> bool:
        team = self.get_by_id(team_id)
        if not team:
            return False
        if team.owner_id == user_id:
            return True
        return TeamMember.query.filter_by(team_id=team_id, user_id=user_id).first() is not None
    
    def get_member_role(self, team_id: str, user_id: str) -> Optional[str]:
        team = self.get_by_id(team_id)
        if not team:
            return None
        if team.owner_id == user_id:
            return 'owner'
        member = TeamMember.query.filter_by(team_id=team_id, user_id=user_id).first()
        return member.role if member else None
    
    def add_member(self, team_id: str, user_id: str, role: str = 'member') -> TeamMember:
        member = TeamMember(team_id=team_id, user_id=user_id, role=role)
        db.session.add(member)
        db.session.commit()
        return member
    
    def remove_member(self, team_id: str, user_id: str) -> bool:
        member = TeamMember.query.filter_by(team_id=team_id, user_id=user_id).first()
        if member:
            db.session.delete(member)
            db.session.commit()
            return True
        return False

