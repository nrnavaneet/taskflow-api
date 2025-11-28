import pytest
from app.services.user_service import UserService

class TestUserService:
    def test_get_user(self, app, test_user):
        with app.app_context():
            service = UserService()
            user = service.get_user(test_user.id)
            assert user is not None
            assert user.email == 'test@example.com'
    
    def test_update_user(self, app, test_user):
        with app.app_context():
            service = UserService()
            updated = service.update_user(test_user.id, {'first_name': 'Updated'})
            assert updated.first_name == 'Updated'
    
    def test_change_password(self, app, test_user):
        with app.app_context():
            service = UserService()
            success = service.change_password(
                test_user.id,
                'testpass123',
                'newpass123'
            )
            assert success is True
            assert test_user.check_password('newpass123')

