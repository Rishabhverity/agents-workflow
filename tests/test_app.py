"""
Test Suite for CRUD Chatbot API
Tests all CRUD operations and chatbot functionality
"""

import pytest
import json
from app import app, items, next_id, init_database


@pytest.fixture
def client():
    """Create test client"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def setup_items():
    """Setup test data"""
    global items, next_id
    items.clear()
    next_id = 1
    items[1] = {
        'id': 1,
        'name': 'Test Laptop',
        'description': 'Test Description',
        'created_at': '2026-01-01T00:00:00',
        'updated_at': '2026-01-01T00:00:00'
    }
    next_id = 2


# ============== API Endpoint Tests ==============

def test_home_endpoint(client):
    """Test home endpoint returns API documentation"""
    response = client.get('/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'message' in data
    assert 'endpoints' in data


def test_get_all_items_empty(client):
    """Test getting all items when empty"""
    items.clear()
    response = client.get('/items')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] is True
    assert data['count'] == 0


def test_get_all_items_with_data(client, setup_items):
    """Test getting all items with data"""
    response = client.get('/items')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] is True
    assert data['count'] == 1
    assert len(data['items']) == 1


def test_get_item_by_id_success(client, setup_items):
    """Test getting specific item by ID"""
    response = client.get('/items/1')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] is True
    assert data['item']['id'] == 1
    assert data['item']['name'] == 'Test Laptop'


def test_get_item_by_id_not_found(client):
    """Test getting non-existent item"""
    response = client.get('/items/999')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['success'] is False


def test_create_item_success(client):
    """Test creating new item"""
    response = client.post('/items',
                          json={'name': 'Phone', 'description': 'iPhone 15'},
                          content_type='application/json')
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['success'] is True
    assert data['item']['name'] == 'Phone'


def test_create_item_missing_name(client):
    """Test creating item without required name"""
    response = client.post('/items',
                          json={'description': 'Test'},
                          content_type='application/json')
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data['success'] is False


def test_update_item_success(client, setup_items):
    """Test updating existing item"""
    response = client.put('/items/1',
                         json={'name': 'Updated Laptop'},
                         content_type='application/json')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] is True
    assert data['item']['name'] == 'Updated Laptop'


def test_update_item_not_found(client):
    """Test updating non-existent item"""
    response = client.put('/items/999',
                         json={'name': 'Updated'},
                         content_type='application/json')
    assert response.status_code == 404


def test_delete_item_success(client, setup_items):
    """Test deleting item"""
    response = client.delete('/items/1')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] is True
    assert 1 not in items


def test_delete_item_not_found(client):
    """Test deleting non-existent item"""
    response = client.delete('/items/999')
    assert response.status_code == 404


# ============== Chatbot Tests ==============

def test_chat_interface_loads(client):
    """Test chat interface page loads"""
    response = client.get('/chat')
    assert response.status_code == 200
    assert b'CRUD Chatbot Assistant' in response.data


def test_chat_create_item(client):
    """Test chatbot create operation"""
    response = client.post('/chat',
                          json={'message': 'Create item Laptop with description Dell XPS'},
                          content_type='application/json')
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['success'] is True
    assert data['operation'] == 'create'


def test_chat_read_all_items(client, setup_items):
    """Test chatbot read all operation"""
    response = client.post('/chat',
                          json={'message': 'Show me all items'},
                          content_type='application/json')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] is True
    assert data['operation'] == 'read'


def test_chat_update_item(client, setup_items):
    """Test chatbot update operation"""
    response = client.post('/chat',
                          json={'message': 'Update item 1 name to MacBook'},
                          content_type='application/json')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] is True
    assert data['operation'] == 'update'


def test_chat_delete_item(client, setup_items):
    """Test chatbot delete operation"""
    response = client.post('/chat',
                          json={'message': 'Delete item 1'},
                          content_type='application/json')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] is True
    assert data['operation'] == 'delete'


def test_chat_help_command(client):
    """Test chatbot help command"""
    response = client.post('/chat',
                          json={'message': 'help'},
                          content_type='application/json')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] is True
    assert 'examples' in data


def test_chat_empty_message(client):
    """Test chatbot with empty message"""
    response = client.post('/chat',
                          json={'message': ''},
                          content_type='application/json')
    assert response.status_code == 400
    data = json.loads(response.data)
    assert data['success'] is False


def test_chat_missing_message(client):
    """Test chatbot without message field"""
    response = client.post('/chat',
                          json={},
                          content_type='application/json')
    assert response.status_code == 400


# ============== Database Tests ==============

def test_database_health_check(client):
    """Test database health check endpoint"""
    response = client.get('/db/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['success'] is True
    assert 'tables' in data


# ============== Error Handling Tests ==============

def test_404_error_handler(client):
    """Test 404 error handling"""
    response = client.get('/nonexistent-endpoint')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert data['success'] is False


# ============== Integration Tests ==============

def test_full_crud_cycle(client):
    """Test complete CRUD lifecycle"""
    items.clear()
    
    # Create
    response = client.post('/items',
                          json={'name': 'Test Item', 'description': 'Test Desc'},
                          content_type='application/json')
    assert response.status_code == 201
    item_id = json.loads(response.data)['item']['id']
    
    # Read
    response = client.get(f'/items/{item_id}')
    assert response.status_code == 200
    
    # Update
    response = client.put(f'/items/{item_id}',
                         json={'name': 'Updated Item'},
                         content_type='application/json')
    assert response.status_code == 200
    
    # Delete
    response = client.delete(f'/items/{item_id}')
    assert response.status_code == 200
    
    # Verify deletion
    response = client.get(f'/items/{item_id}')
    assert response.status_code == 404


def test_chatbot_full_conversation(client):
    """Test chatbot conversation flow"""
    items.clear()
    
    # Create via chatbot
    response = client.post('/chat',
                          json={'message': 'Create item Phone'},
                          content_type='application/json')
    assert response.status_code == 201
    
    # List items
    response = client.post('/chat',
                          json={'message': 'Show all items'},
                          content_type='application/json')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['result']['count'] > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--cov=app', '--cov=chatbot'])
