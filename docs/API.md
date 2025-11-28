# API Documentation

## Authentication

All API endpoints (except `/api/auth/*`) require authentication via JWT token.

Include the token in the Authorization header:
```
Authorization: Bearer <token>
```

## Endpoints

### Auth
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login
- `POST /api/auth/refresh` - Refresh access token

### Users
- `GET /api/users/me` - Get current user
- `PUT /api/users/me` - Update current user
- `PUT /api/users/me/password` - Change password
- `GET /api/users/<user_id>` - Get user by ID
- `GET /api/users/search?q=<query>` - Search users

### Projects
- `GET /api/projects` - List user's projects
- `POST /api/projects` - Create project
- `GET /api/projects/<id>` - Get project
- `PUT /api/projects/<id>` - Update project
- `DELETE /api/projects/<id>` - Delete project

### Tasks
- `GET /api/tasks` - List tasks
- `POST /api/tasks` - Create task
- `GET /api/tasks/<id>` - Get task
- `PUT /api/tasks/<id>` - Update task
- `DELETE /api/tasks/<id>` - Delete task

## TODO: Complete API documentation
## TODO: Add request/response examples
## TODO: Add error code documentation

