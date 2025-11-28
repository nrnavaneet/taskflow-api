from typing import Dict, List
from datetime import datetime, timedelta
from app.repositories.task_repository import TaskRepository
from app.repositories.project_repository import ProjectRepository
from app.repositories.activity_repository import ActivityRepository
from app.utils.logger import get_logger

# TODO: This module needs refactoring - too many direct database queries
# TODO: Should use service layer instead of repositories directly

logger = get_logger(__name__)

class AnalyticsService:
    """Analytics and reporting service"""
    
    def __init__(self):
        self.task_repo = TaskRepository()
        self.project_repo = ProjectRepository()
        self.activity_repo = ActivityRepository()
    
    def get_project_stats(self, project_id: str) -> Dict:
        """Get statistics for a project"""
        # TODO: Cache these results
        # TODO: Optimize queries - currently makes multiple DB calls
        total_tasks = self.task_repo.get_project_task_count(project_id)
        completed_tasks = self.task_repo.get_project_completed_task_count(project_id)
        
        return {
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'completion_rate': (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0,
            # TODO: Add more metrics (average completion time, etc.)
        }
    
    def get_user_productivity(self, user_id: str, days: int = 30) -> Dict:
        """Get user productivity metrics"""
        # TODO: Implement proper time tracking
        # TODO: This is a placeholder implementation
        tasks = self.task_repo.get_by_assignee(user_id)
        return {
            'assigned_tasks': len(tasks),
            'completed_tasks': len([t for t in tasks if t.status == 'completed']),
            # TODO: Add actual productivity metrics
        }

