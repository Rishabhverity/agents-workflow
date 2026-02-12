"""
Test Suite for Chatbot NLP Functionality
Tests intent recognition and response generation
"""

import pytest
from chatbot import CRUDChatbot


@pytest.fixture
def chatbot():
    """Create chatbot instance"""
    return CRUDChatbot()


# ============== Intent Recognition Tests ==============

def test_identify_create_operation(chatbot):
    """Test create intent recognition"""
    texts = [
        "create a new item",
        "add an item",
        "I want to create something",
        "make a new item"
    ]
    for text in texts:
        result = chatbot._identify_operation(text)
        assert result == 'create', f"Failed for: {text}"


def test_identify_read_operation(chatbot):
    """Test read intent recognition"""
    texts = [
        "show me all items",
        "get all items",
        "list items",
        "what items do we have"
    ]
    for text in texts:
        result = chatbot._identify_operation(text)
        assert result == 'read', f"Failed for: {text}"


def test_identify_update_operation(chatbot):
    """Test update intent recognition"""
    texts = [
        "update item 1",
        "modify the item",
        "change item 2",
        "edit item"
    ]
    for text in texts:
        result = chatbot._identify_operation(text)
        assert result == 'update', f"Failed for: {text}"


def test_identify_delete_operation(chatbot):
    """Test delete intent recognition"""
    texts = [
        "delete item 1",
        "remove item 2",
        "erase item",
        "I want to delete something"
    ]
    for text in texts:
        result = chatbot._identify_operation(text)
        assert result == 'delete', f"Failed for: {text}"


def test_identify_help_operation(chatbot):
    """Test help intent recognition"""
    texts = [
        "help",
        "what can you do",
        "how to use this",
        "guide"
    ]
    for text in texts:
        result = chatbot._identify_operation(text)
        assert result == 'help', f"Failed for: {text}"


# ============== Data Extraction Tests ==============

def test_extract_item_name(chatbot):
    """Test name extraction from text"""
    result = chatbot._extract_field("create item called Laptop", ['called', 'named'])
    assert result == 'Laptop'


def test_extract_description(chatbot):
    """Test description extraction"""
    result = chatbot._extract_field("with description Dell XPS 15", ['description'])
    assert result == 'Dell XPS 15'


def test_extract_item_id(chatbot):
    """Test ID extraction"""
    import re
    text = "update item 5"
    match = re.search(r'(\d+)', text)
    assert match
    assert int(match.group(1)) == 5


# ============== CREATE Processing Tests ==============

def test_process_create_with_full_data(chatbot):
    """Test create with complete information"""
    result = chatbot._process_create("create item Laptop with description Dell XPS")
    assert result['operation'] == 'create'
    assert result['status'] == 'ready'
    assert result['data']['name'] == 'Laptop'


def test_process_create_with_name_only(chatbot):
    """Test create with only name"""
    result = chatbot._process_create("create item called Phone")
    assert result['operation'] == 'create'
    assert result['status'] == 'ready'
    assert result['data']['name'] == 'Phone'
    assert result['data']['description'] == ''


def test_process_create_missing_name(chatbot):
    """Test create without name prompts for input"""
    result = chatbot._process_create("I want to create something")
    assert result['operation'] == 'create'
    assert result['status'] == 'needs_input'
    assert 'name' in result['missing']


# ============== READ Processing Tests ==============

def test_process_read_all_items(chatbot):
    """Test read all items"""
    result = chatbot._process_read("show me all items")
    assert result['operation'] == 'read'
    assert result['status'] == 'ready'
    assert result['target'] == 'all'


def test_process_read_specific_item(chatbot):
    """Test read specific item by ID"""
    result = chatbot._process_read("get item 5")
    assert result['operation'] == 'read'
    assert result['status'] == 'ready'
    assert result['target'] == 'single'
    assert result['item_id'] == 5


# ============== UPDATE Processing Tests ==============

def test_process_update_with_id_and_name(chatbot):
    """Test update with ID and new name"""
    result = chatbot._process_update("update item 3 name to MacBook")
    assert result['operation'] == 'update'
    assert result['status'] == 'ready'
    assert result['item_id'] == 3
    assert 'name' in result['data']


def test_process_update_missing_id(chatbot):
    """Test update without ID prompts for input"""
    result = chatbot._process_update("update the item")
    assert result['operation'] == 'update'
    assert result['status'] == 'needs_input'
    assert 'item_id' in result['missing']


def test_process_update_missing_fields(chatbot):
    """Test update with ID but no fields"""
    result = chatbot._process_update("update item 1")
    assert result['operation'] == 'update'
    assert result['status'] == 'needs_input'
    assert 'fields' in result['missing']


# ============== DELETE Processing Tests ==============

def test_process_delete_with_id(chatbot):
    """Test delete with item ID"""
    result = chatbot._process_delete("delete item 2")
    assert result['operation'] == 'delete'
    assert result['status'] == 'ready'
    assert result['item_id'] == 2
    assert result['confirmation_required'] is True


def test_process_delete_missing_id(chatbot):
    """Test delete without ID prompts for input"""
    result = chatbot._process_delete("delete something")
    assert result['operation'] == 'delete'
    assert result['status'] == 'needs_input'
    assert 'item_id' in result['missing']


# ============== Full Request Processing Tests ==============

def test_full_request_create(chatbot):
    """Test full request processing for create"""
    result = chatbot.process_request("Create a new item called Tablet")
    assert result['operation'] == 'create'
    assert result['status'] == 'ready'
    assert result['data']['name'] == 'Tablet'


def test_full_request_read(chatbot):
    """Test full request processing for read"""
    result = chatbot.process_request("Show all items")
    assert result['operation'] == 'read'
    assert result['status'] == 'ready'


def test_full_request_update(chatbot):
    """Test full request processing for update"""
    result = chatbot.process_request("Update item 1 name to NewName")
    assert result['operation'] == 'update'
    assert result['status'] == 'ready'


def test_full_request_delete(chatbot):
    """Test full request processing for delete"""
    result = chatbot.process_request("Delete item 3")
    assert result['operation'] == 'delete'
    assert result['status'] == 'ready'


def test_full_request_help(chatbot):
    """Test full request processing for help"""
    result = chatbot.process_request("help")
    assert result['operation'] == 'help'
    assert 'examples' in result


def test_full_request_unknown(chatbot):
    """Test full request with unknown intent"""
    result = chatbot.process_request("random gibberish")
    assert result['operation'] == 'unknown'
    assert result['status'] == 'needs_clarification'


# ============== Response Formatting Tests ==============

def test_format_help_response(chatbot):
    """Test help response formatting"""
    result = chatbot._get_help_response()
    formatted = chatbot.format_response(result)
    assert '🤖' in formatted
    assert 'Create' in formatted
    assert 'Read' in formatted


def test_format_regular_response(chatbot):
    """Test regular response formatting"""
    result = {'operation': 'create', 'message': 'Item created'}
    formatted = chatbot.format_response(result)
    assert '🤖' in formatted
    assert 'Item created' in formatted


# ============== Edge Cases ==============

def test_case_insensitive_processing(chatbot):
    """Test case insensitive input"""
    result1 = chatbot.process_request("CREATE ITEM LAPTOP")
    result2 = chatbot.process_request("create item laptop")
    assert result1['operation'] == result2['operation']


def test_whitespace_handling(chatbot):
    """Test whitespace handling"""
    result = chatbot.process_request("  create   item   phone  ")
    assert result['operation'] == 'create'


def test_multiple_ids_in_text(chatbot):
    """Test when multiple numbers appear"""
    result = chatbot.process_request("update item 5 quantity to 10")
    assert result['item_id'] == 5


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
