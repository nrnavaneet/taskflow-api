# Database Migrations

This directory contains database migration scripts managed by Flask-Migrate.

## Creating Migrations

```bash
python manage.py db migrate -m "Description of changes"
```

## Applying Migrations

```bash
python manage.py db upgrade
```

## Rolling Back

```bash
python manage.py db downgrade
```

