#!/usr/bin/env python
"""
Script to seed database with sample data for development.
TODO: Make this more comprehensive
TODO: Add command-line arguments for customization
"""
from app import create_app, db
from app.models.user import User
from app.models.project import Project
from app.models.task import Task
from app.models.team import Team

def seed_data():
    app = create_app()
    with app.app_context():
        # Create sample users
        users = []
        for i in range(5):
            user = User(
                email=f'user{i}@example.com',
                username=f'user{i}',
                first_name=f'User{i}',
                last_name='Test'
            )
            user.set_password('password123')
            users.append(user)
            db.session.add(user)
        
        db.session.commit()
        
        # Create sample team
        team = Team(
            name='Development Team',
            description='Main development team',
            owner_id=users[0].id
        )
        db.session.add(team)
        db.session.commit()
        
        # Create sample project
        project = Project(
            name='Sample Project',
            description='A sample project for testing',
            owner_id=users[0].id,
            team_id=team.id,
            status='active'
        )
        db.session.add(project)
        db.session.commit()
        
        # Create sample tasks
        for i in range(10):
            task = Task(
                title=f'Task {i+1}',
                description=f'Description for task {i+1}',
                project_id=project.id,
                created_by=users[0].id,
                assigned_to=users[i % len(users)].id if i < len(users) else None,
                status='todo' if i % 2 == 0 else 'in_progress',
                priority='high' if i < 3 else 'medium'
            )
            db.session.add(task)
        
        db.session.commit()
        print("Sample data seeded successfully")

if __name__ == '__main__':
    seed_data()

