#!/usr/bin/env python
"""
Script to cleanup old data (archived projects, old activity logs, etc.)
TODO: Add date threshold as parameter
TODO: Add dry-run mode
"""
from app import create_app, db
from app.models.activity_log import ActivityLog
from app.models.project import Project
from datetime import datetime, timedelta

def cleanup_old_data(days=90):
    """Clean up data older than specified days"""
    app = create_app()
    with app.app_context():
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Clean old activity logs
        old_logs = ActivityLog.query.filter(ActivityLog.created_at < cutoff_date).all()
        count = len(old_logs)
        for log in old_logs:
            db.session.delete(log)
        
        db.session.commit()
        print(f"Deleted {count} old activity logs")
        
        # TODO: Clean archived projects
        # TODO: Clean old notifications
        # TODO: Clean orphaned attachments

if __name__ == '__main__':
    cleanup_old_data(90)

