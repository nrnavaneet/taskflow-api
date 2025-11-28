import pytest
import json

class TestAuthRoutes:
    def test_register_endpoint(self, client):
        response = client.post('/api/auth/register', json={
            'email': 'newuser@test.com',
            'username': 'newuser',
            'password': 'password123'
        })
        assert response.status_code == 201
        data = json.loads(response.data)
        assert 'access_token' in data
    
    def test_login_endpoint(self, client, test_user):
        response = client.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'testpass123'
        })
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'access_token' in data
    
    def test_login_invalid_credentials(self, client):
        response = client.post('/api/auth/login', json={
            'email': 'wrong@example.com',
            'password': 'wrongpass'
        })
        assert response.status_code == 401

