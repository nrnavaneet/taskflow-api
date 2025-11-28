import pytest
from app.services.auth_service import AuthService
from app.models.user import User
from app import db

class TestAuthService:
    def test_register_success(self, app):
        with app.app_context():
            service = AuthService()
            result = service.register(
                email='newuser@example.com',
                username='newuser',
                password='password123'
            )
            assert 'user' in result
            assert 'access_token' in result
            assert result['user']['email'] == 'newuser@example.com'
    
    def test_register_duplicate_email(self, app):
        with app.app_context():
            service = AuthService()
            service.register('test@example.com', 'user1', 'pass123')
            
            with pytest.raises(ValueError):
                service.register('test@example.com', 'user2', 'pass123')
    
    def test_login_success(self, app, test_user):
        with app.app_context():
            service = AuthService()
            result = service.login('test@example.com', 'testpass123')
            assert result is not None
            assert 'access_token' in result
    
    def test_login_invalid_credentials(self, app):
        with app.app_context():
            service = AuthService()
            result = service.login('nonexistent@example.com', 'wrongpass')
            assert result is None

