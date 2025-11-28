# Architecture Documentation

## Overview

TaskFlow API follows a layered architecture pattern:

1. **Routes Layer** (`app/routes/`) - HTTP endpoints
2. **Services Layer** (`app/services/`) - Business logic
3. **Repositories Layer** (`app/repositories/`) - Data access
4. **Models Layer** (`app/models/`) - Database models

## Data Flow

```
HTTP Request → Route → Service → Repository → Database
                ↓
HTTP Response ← Route ← Service ← Repository ← Database
```

## Cross-Cutting Concerns

- **Authentication**: JWT-based, handled in middleware
- **Logging**: Centralized in `app/utils/logger.py`
- **Error Handling**: Global error handlers in `app/middleware/error_handler.py`

## TODO: Add more detailed architecture documentation
## TODO: Document design patterns used
## TODO: Add sequence diagrams

