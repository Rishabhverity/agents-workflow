"""
Conversational Chatbot Assistant for CRUD Operations
Interprets natural language requests and maps them to CRUD operations
"""

import re
from typing import Dict, Tuple, Optional


class CRUDChatbot:
    """
    Natural Language Processor for CRUD operations.
    Interprets user intent and extracts relevant data from conversational requests.
    """
    
    def __init__(self):
        # Intent patterns for CRUD operations
        self.create_patterns = [
            r'(?:create|add|new|make|insert)\s+(?:a\s+)?(?:new\s+)?item',
            r'(?:i\s+)?(?:want|need|would like)\s+to\s+(?:create|add|make)',
            r'(?:can you|please)\s+(?:create|add|make)',
        ]
        
        self.read_patterns = [
            r'(?:show|get|find|list|view|display|retrieve)\s+(?:me\s+)?(?:all\s+)?(?:the\s+)?items?',
            r'(?:what|which)\s+items?',
            r'(?:i\s+)?(?:want|need|would like)\s+to\s+(?:see|view|get)',
            r'show\s+(?:me\s+)?(?:item\s+)?(?:id\s+)?(\d+)',
            r'get\s+(?:item\s+)?(?:id\s+)?(\d+)',
        ]
        
        self.update_patterns = [
            r'(?:update|modify|change|edit|alter)\s+(?:the\s+)?item',
            r'(?:i\s+)?(?:want|need|would like)\s+to\s+(?:update|modify|change|edit)',
            r'(?:can you|please)\s+(?:update|modify|change|edit)',
        ]
        
        self.delete_patterns = [
            r'(?:delete|remove|erase|drop)\s+(?:the\s+)?item',
            r'(?:i\s+)?(?:want|need|would like)\s+to\s+(?:delete|remove)',
            r'(?:can you|please)\s+(?:delete|remove)',
        ]
    
    def process_request(self, user_input: str) -> Dict:
        """
        Main processing function that determines intent and extracts data.
        
        Args:
            user_input: User's natural language request
            
        Returns:
            Dictionary containing operation type, data, and metadata
        """
        user_input = user_input.lower().strip()
        
        # Determine operation type
        operation = self._identify_operation(user_input)
        
        if operation == 'create':
            return self._process_create(user_input)
        elif operation == 'read':
            return self._process_read(user_input)
        elif operation == 'update':
            return self._process_update(user_input)
        elif operation == 'delete':
            return self._process_delete(user_input)
        elif operation == 'help':
            return self._get_help_response()
        else:
            return self._get_clarification_response(user_input)
    
    def _identify_operation(self, text: str) -> str:
        """Identify which CRUD operation the user wants to perform"""
        
        # Check for help requests
        if any(word in text for word in ['help', 'what can', 'how to', 'guide', 'instructions']):
            return 'help'
        
        # Check patterns in order of specificity
        if self._matches_patterns(text, self.delete_patterns):
            return 'delete'
        if self._matches_patterns(text, self.update_patterns):
            return 'update'
        if self._matches_patterns(text, self.create_patterns):
            return 'create'
        if self._matches_patterns(text, self.read_patterns):
            return 'read'
        
        return 'unknown'
    
    def _matches_patterns(self, text: str, patterns: list) -> bool:
        """Check if text matches any of the given patterns"""
        return any(re.search(pattern, text, re.IGNORECASE) for pattern in patterns)
    
    def _process_create(self, text: str) -> Dict:
        """Process CREATE operation request"""
        
        # Extract item name
        name = self._extract_field(text, ['name', 'called', 'titled'])
        
        # Extract description
        description = self._extract_field(text, ['description', 'described as', 'about'])
        
        if not name:
            return {
                'operation': 'create',
                'status': 'needs_input',
                'missing': ['name'],
                'message': "I'd be happy to create a new item! What would you like to name it?",
                'prompt': 'name'
            }
        
        return {
            'operation': 'create',
            'status': 'ready',
            'data': {
                'name': name,
                'description': description or ''
            },
            'message': f"Creating item '{name}'" + (f" with description '{description}'" if description else "")
        }
    
    def _process_read(self, text: str) -> Dict:
        """Process READ operation request"""
        
        # Check for specific ID
        id_match = re.search(r'(?:id\s+)?(\d+)', text)
        
        if id_match:
            item_id = int(id_match.group(1))
            return {
                'operation': 'read',
                'status': 'ready',
                'target': 'single',
                'item_id': item_id,
                'message': f"Retrieving item with ID {item_id}"
            }
        else:
            return {
                'operation': 'read',
                'status': 'ready',
                'target': 'all',
                'message': "Retrieving all items"
            }
    
    def _process_update(self, text: str) -> Dict:
        """Process UPDATE operation request"""
        
        # Extract item ID
        id_match = re.search(r'(?:item\s+)?(?:id\s+)?(\d+)', text)
        
        if not id_match:
            return {
                'operation': 'update',
                'status': 'needs_input',
                'missing': ['item_id'],
                'message': "Which item would you like to update? Please provide the item ID.",
                'prompt': 'item_id'
            }
        
        item_id = int(id_match.group(1))
        
        # Extract new values
        name = self._extract_field(text, ['name', 'called', 'rename to'])
        description = self._extract_field(text, ['description', 'described as'])
        
        if not name and not description:
            return {
                'operation': 'update',
                'status': 'needs_input',
                'missing': ['fields'],
                'item_id': item_id,
                'message': f"What would you like to update for item {item_id}? (name, description, or both)",
                'prompt': 'fields'
            }
        
        data = {}
        if name:
            data['name'] = name
        if description:
            data['description'] = description
        
        return {
            'operation': 'update',
            'status': 'ready',
            'item_id': item_id,
            'data': data,
            'message': f"Updating item {item_id}"
        }
    
    def _process_delete(self, text: str) -> Dict:
        """Process DELETE operation request"""
        
        # Extract item ID
        id_match = re.search(r'(?:item\s+)?(?:id\s+)?(\d+)', text)
        
        if not id_match:
            return {
                'operation': 'delete',
                'status': 'needs_input',
                'missing': ['item_id'],
                'message': "Which item would you like to delete? Please provide the item ID.",
                'prompt': 'item_id'
            }
        
        item_id = int(id_match.group(1))
        
        return {
            'operation': 'delete',
            'status': 'ready',
            'item_id': item_id,
            'message': f"Deleting item {item_id}",
            'confirmation_required': True
        }
    
    def _extract_field(self, text: str, keywords: list) -> Optional[str]:
        """Extract field value based on keywords"""
        
        for keyword in keywords:
            # Pattern: "name: value" or "name is value" or "name = value"
            pattern = rf'{keyword}\s*(?:is|:|=)?\s*["\']?([^"\']+?)["\']?(?:\s+(?:and|with|description)|$)'
            match = re.search(pattern, text, re.IGNORECASE)
            
            if match:
                value = match.group(1).strip()
                # Clean up common trailing words
                value = re.sub(r'\s+(?:and|with|that|which|having).*$', '', value, flags=re.IGNORECASE)
                return value
        
        return None
    
    def _get_help_response(self) -> Dict:
        """Provide help and usage examples"""
        return {
            'operation': 'help',
            'status': 'complete',
            'message': "I can help you manage items with natural language! Here's what you can do:",
            'examples': {
                'Create': [
                    "Create a new item called 'Laptop' with description 'Dell XPS 15'",
                    "Add an item named 'Phone'",
                    "I want to create a new item"
                ],
                'Read': [
                    "Show me all items",
                    "Get item 5",
                    "What items do we have?",
                    "List all items"
                ],
                'Update': [
                    "Update item 3 name to 'Tablet'",
                    "Change item 2 description to 'Updated info'",
                    "Modify item 1"
                ],
                'Delete': [
                    "Delete item 4",
                    "Remove item 2",
                    "I want to delete item 6"
                ]
            }
        }
    
    def _get_clarification_response(self, text: str) -> Dict:
        """Request clarification when intent is unclear"""
        return {
            'operation': 'unknown',
            'status': 'needs_clarification',
            'message': "I'm not sure what you'd like to do. Could you rephrase that? "
                      "You can create, view, update, or delete items. Say 'help' for examples.",
            'original_input': text
        }
    
    def format_response(self, result: Dict) -> str:
        """
        Format chatbot response for display to user.
        
        Args:
            result: Processing result dictionary
            
        Returns:
            Formatted response string
        """
        if result.get('operation') == 'help':
            response = f"🤖 {result['message']}\n\n"
            for operation, examples in result['examples'].items():
                response += f"**{operation}:**\n"
                for example in examples:
                    response += f"  • \"{example}\"\n"
                response += "\n"
            return response
        
        return f"🤖 {result['message']}"
