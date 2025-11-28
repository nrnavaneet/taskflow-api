# TaskFlow API

A project management and collaboration API built with Flask. This system allows teams to manage projects, tasks, comments, and user permissions.

## Features

- User authentication and authorization
- Project and task management
- Team collaboration features
- Activity tracking and notifications
- File attachments
- Search and filtering

## Setup

```bash
pip install -r requirements.txt
python manage.py db upgrade
python run.py
```

## Architecture

The application follows a layered architecture:
- **Routes**: HTTP endpoints
- **Services**: Business logic
- **Repositories**: Data access layer
- **Models**: Database models

## License

MIT

