"""
Flask CRUD API - A simple RESTful API for managing items with Conversational Assistant
"""

from flask import Flask, jsonify, request, render_template_string
from datetime import datetime
import sqlite3
import os
import uuid
from chatbot import CRUDChatbot

app = Flask(__name__)

# In-memory data store
items = {}
next_id = 1

# Pending confirmation storage
pending_confirmations = {}

# Database configuration
DATABASE_FILE = 'app_database.db'


def format_as_html_table(data, columns=None):
    """
    Convert data to HTML table format.
    
    Args:
        data: List of dicts or tuples
        columns: Optional list of column names
    
    Returns:
        HTML table string
    """
    if not data:
        return '<p>No data to display</p>'
    
    # Handle list of dicts
    if isinstance(data[0], dict):
        if not columns:
            columns = list(data[0].keys())
        rows = [[str(row.get(col, '')) for col in columns] for row in data]
    # Handle list of tuples
    else:
        if not columns:
            columns = [f'Column {i+1}' for i in range(len(data[0]))]
        rows = [[str(val) for val in row] for row in data]
    
    # Build HTML table
    html = '<table style="width:100%; border-collapse:collapse; margin:10px 0;">'
    html += '<thead><tr style="background:#667eea; color:white;">'
    for col in columns:
        html += f'<th style="padding:8px; border:1px solid #ddd; text-align:left;">{col}</th>'
    html += '</tr></thead><tbody>'
    
    for i, row in enumerate(rows):
        bg_color = '#f9f9f9' if i % 2 == 0 else 'white'
        html += f'<tr style="background:{bg_color};">'
        for val in row:
            html += f'<td style="padding:8px; border:1px solid #ddd;">{val}</td>'
        html += '</tr>'
    
    html += '</tbody></table>'
    return html


def init_database():
    """
    Initialize SQLite database and create tables for cart functionality.
    This function is called once at application startup.
    """
    # Create database connection
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    
    # Enable foreign key constraints
    cursor.execute('PRAGMA foreign_keys = ON;')
    
    # Create Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create Products table (for items that can be added to cart)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL DEFAULT 0.0,
            stock INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create Carts table (one cart per user)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS carts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Create Cart Items table (junction table for cart-product relationship)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cart_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cart_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cart_id) REFERENCES carts(id) ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
            UNIQUE(cart_id, product_id)
        )
    ''')
    
    # Create indexes for better query performance
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_carts_user_id ON carts(user_id);')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_cart_items_cart_id ON cart_items(cart_id);')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_cart_items_product_id ON cart_items(product_id);')
    
    # Commit changes and close connection
    conn.commit()
    conn.close()
    
    print(f"Database initialized successfully: {DATABASE_FILE}")


# Initialize database on application startup
init_database()

# Initialize chatbot
chatbot = CRUDChatbot()


@app.route('/')
def home():
    """Welcome endpoint with API documentation"""
    return jsonify({
        'message': 'Welcome to the CRUD API with Conversational Assistant',
        'endpoints': {
            'GET /items': 'Get all items',
            'GET /items/<id>': 'Get a specific item by ID',
            'POST /items': 'Create a new item (requires JSON body with "name" and "description")',
            'PUT /items/<id>': 'Update an existing item (requires JSON body)',
            'DELETE /items/<id>': 'Delete an item by ID',
            'GET /db/health': 'Check database connection and view tables',
            'GET /chat': 'Interactive chatbot interface (web UI)',
            'POST /chat': 'Send natural language request to chatbot (JSON: {"message": "your request"})'
        }
    })


@app.route('/db/health', methods=['GET'])
def db_health():
    """Database health check - Verify database connection and list tables"""
    try:
        conn = sqlite3.connect(DATABASE_FILE)
        cursor = conn.cursor()
        
        # Get list of all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
        tables = [row[0] for row in cursor.fetchall()]
        
        # Get row counts for each table
        table_info = {}
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table};")
            count = cursor.fetchone()[0]
            table_info[table] = count
        
        # Get database file size
        db_size = os.path.getsize(DATABASE_FILE)
        
        conn.close()
        
        return jsonify({
            'success': True,
            'database': {
                'file': DATABASE_FILE,
                'size_bytes': db_size,
                'size_kb': round(db_size / 1024, 2),
                'connected': True
            },
            'tables': table_info,
            'message': 'Database connection successful'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'Database connection failed'
        }), 500


@app.route('/chat', methods=['GET'])
def chat_interface():
    """Serve the interactive chatbot web interface"""
    html_template = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CRUD Chatbot Assistant</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }
        
        .container {
            width: 90%;
            max-width: 800px;
            height: 90vh;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 24px;
            margin-bottom: 5px;
        }
        
        .header p {
            font-size: 14px;
            opacity: 0.9;
        }
        
        .chat-area {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: #f5f5f5;
        }
        
        .message {
            margin-bottom: 15px;
            display: flex;
            align-items: flex-start;
        }
        
        .message.user {
            justify-content: flex-end;
        }
        
        .message-bubble {
            max-width: 70%;
            padding: 12px 16px;
            border-radius: 18px;
            line-height: 1.4;
        }
        
        .message.user .message-bubble {
            background: #667eea;
            color: white;
            border-bottom-right-radius: 4px;
        }
        
        .message.bot .message-bubble {
            background: white;
            color: #333;
            border-bottom-left-radius: 4px;
            box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
        }
        
        .message-icon {
            width: 32px;
            height: 32px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 10px;
            font-size: 18px;
            flex-shrink: 0;
        }
        
        .message.user .message-icon {
            background: #764ba2;
            color: white;
        }
        
        .message.bot .message-icon {
            background: #667eea;
            color: white;
        }
        
        .data-display {
            background: #f9f9f9;
            border-left: 3px solid #667eea;
            padding: 10px;
            margin-top: 10px;
            border-radius: 4px;
            font-family: monospace;
            font-size: 13px;
            white-space: pre-wrap;
            word-break: break-all;
        }
        
        .examples {
            background: #e8f4f8;
            padding: 10px;
            margin-top: 10px;
            border-radius: 8px;
            font-size: 13px;
        }
        
        .examples strong {
            display: block;
            margin-top: 8px;
            color: #667eea;
        }
        
        .examples ul {
            margin-left: 20px;
            margin-top: 5px;
        }
        
        .input-area {
            padding: 20px;
            background: white;
            border-top: 1px solid #ddd;
            display: flex;
            gap: 10px;
        }
        
        #userInput {
            flex: 1;
            padding: 12px 16px;
            border: 2px solid #e0e0e0;
            border-radius: 25px;
            font-size: 14px;
            outline: none;
            transition: border-color 0.3s;
        }
        
        #userInput:focus {
            border-color: #667eea;
        }
        
        #sendBtn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 12px 30px;
            border-radius: 25px;
            cursor: pointer;
            font-size: 14px;
            font-weight: 600;
            transition: transform 0.2s;
        }
        
        #sendBtn:hover {
            transform: scale(1.05);
        }
        
        #sendBtn:active {
            transform: scale(0.95);
        }
        
        #sendBtn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }
        
        .quick-actions {
            padding: 10px 20px;
            background: #f9f9f9;
            border-top: 1px solid #e0e0e0;
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }
        
        .quick-btn {
            padding: 6px 12px;
            background: white;
            border: 1px solid #667eea;
            color: #667eea;
            border-radius: 15px;
            cursor: pointer;
            font-size: 12px;
            transition: all 0.2s;
        }
        
        .quick-btn:hover {
            background: #667eea;
            color: white;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 CRUD Chatbot Assistant</h1>
            <p>Manage your items using natural conversation</p>
        </div>
        
        <div class="quick-actions">
            <button class="quick-btn" onclick="quickSend('Show me all items')">📋 List All</button>
            <button class="quick-btn" onclick="quickSend('Create a new item')">➕ Create</button>
            <button class="quick-btn" onclick="quickSend('Help')">❓ Help</button>
        </div>
        
        <div class="chat-area" id="chatArea">
            <div class="message bot">
                <div class="message-icon">🤖</div>
                <div class="message-bubble">
                    Hello! I'm your CRUD assistant with two modes:<br><br>
                    <strong>1. Natural Language:</strong> "Show me all items" or "Create a new item called Laptop"<br>
                    <strong>2. Explicit CRUD (with confirmation):</strong><br>
                    <code style="background:#f0f0f0; padding:2px 6px; border-radius:3px;">crud:create:memory:items:{"name":"Laptop","description":"Dell XPS"}</code><br>
                    <code style="background:#f0f0f0; padding:2px 6px; border-radius:3px;">crud:read:sqlite:users:{}</code><br>
                    <code style="background:#f0f0f0; padding:2px 6px; border-radius:3px;">crud:update:memory:items:{"id":1,"name":"MacBook"}</code><br>
                    <code style="background:#f0f0f0; padding:2px 6px; border-radius:3px;">crud:delete:sqlite:products:{"id":5}</code>
                </div>
            </div>
        </div>
        
        <div class="input-area">
            <input type="text" id="userInput" placeholder="Type your request here..." 
                   onkeypress="if(event.key==='Enter') sendMessage()">
            <button id="sendBtn" onclick="sendMessage()">Send</button>
        </div>
    </div>
    
    <script>
        function addMessage(text, isUser, data = null) {
            const chatArea = document.getElementById('chatArea');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${isUser ? 'user' : 'bot'}`;
            
            let dataHtml = '';
            if (data) {
                dataHtml = `<div class="data-display">${JSON.stringify(data, null, 2)}</div>`;
            }
            
            let content = `
                <div class="message-icon">${isUser ? '👤' : '🤖'}</div>
                <div class="message-bubble">
                    ${text}
                    ${dataHtml}
                </div>
            `;
            
            messageDiv.innerHTML = content;
            chatArea.appendChild(messageDiv);
            chatArea.scrollTop = chatArea.scrollHeight;
        }
        
        function quickSend(message) {
            document.getElementById('userInput').value = message;
            sendMessage();
        }
        
        async function sendMessage() {
            const input = document.getElementById('userInput');
            const sendBtn = document.getElementById('sendBtn');
            const message = input.value.trim();
            
            if (!message) return;
            
            // Disable input
            input.disabled = true;
            sendBtn.disabled = true;
            
            // Show user message
            addMessage(message, true);
            input.value = '';
            
            try {
                // Check if message is explicit CRUD command
                if (message.toLowerCase().startsWith('crud:')) {
                    await handleCrudCommand(message);
                } else {
                    // Send to chatbot API
                    const response = await fetch('/chat', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({ message: message })
                    });
                    
                    const result = await response.json();
                    
                    // Show bot response
                    let botMessage = result.response || result.message || 'I received your request.';
                    let displayData = result.result || null;
                    
                    addMessage(botMessage, false, displayData);
                }
                
            } catch (error) {
                addMessage('Sorry, I encountered an error processing your request. Please try again.', false);
                console.error('Error:', error);
            } finally {
                // Re-enable input
                input.disabled = false;
                sendBtn.disabled = false;
                input.focus();
            }
        }
        
        async function handleCrudCommand(message) {
            // Parse CRUD command: crud:operation:storage:table:data
            // Example: crud:create:memory:items:{"name":"Laptop","description":"Dell XPS"}
            const parts = message.substring(5).split(':');
            if (parts.length < 3) {
                addMessage('Invalid CRUD format. Use: crud:operation:storage:table:data', false);
                return;
            }
            
            const operation = parts[0].trim();
            const storage = parts[1].trim();
            const table = parts[2].trim();
            const dataStr = parts.slice(3).join(':').trim();
            
            let data = {};
            if (dataStr) {
                try {
                    data = JSON.parse(dataStr);
                } catch (e) {
                    addMessage('Invalid JSON data format', false);
                    return;
                }
            }
            
            // Step 1: Request confirmation
            const confirmResponse = await fetch('/crud/confirm', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ operation, storage, table, data })
            });
            
            const confirmResult = await confirmResponse.json();
            
            if (!confirmResult.success) {
                addMessage(`❌ ${confirmResult.error}`, false);
                return;
            }
            
            // Show preview with confirmation buttons
            const chatArea = document.getElementById('chatArea');
            const messageDiv = document.createElement('div');
            messageDiv.className = 'message bot';
            
            messageDiv.innerHTML = `
                <div class="message-icon">🤖</div>
                <div class="message-bubble">
                    <strong>${confirmResult.operation_details}</strong>
                    <div style="margin:10px 0;">${confirmResult.preview_html}</div>
                    <div style="margin-top:10px;">
                        <button onclick="executeOperation('${confirmResult.token}', true)" 
                                style="background:#667eea; color:white; border:none; padding:8px 16px; border-radius:5px; margin-right:8px; cursor:pointer;">
                            ✓ Confirm
                        </button>
                        <button onclick="executeOperation('${confirmResult.token}', false)" 
                                style="background:#ccc; color:#333; border:none; padding:8px 16px; border-radius:5px; cursor:pointer;">
                            ✗ Cancel
                        </button>
                    </div>
                </div>
            `;
            
            chatArea.appendChild(messageDiv);
            chatArea.scrollTop = chatArea.scrollHeight;
        }
        
        async function executeOperation(token, confirm) {
            try {
                const response = await fetch('/crud/execute', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ token, confirm })
                });
                
                const result = await response.json();
                
                if (result.success) {
                    let message = result.message;
                    if (result.result_html) {
                        message += `<div style="margin-top:10px;">${result.result_html}</div>`;
                    }
                    
                    const chatArea = document.getElementById('chatArea');
                    const messageDiv = document.createElement('div');
                    messageDiv.className = 'message bot';
                    messageDiv.innerHTML = `
                        <div class="message-icon">🤖</div>
                        <div class="message-bubble">${message}</div>
                    `;
                    chatArea.appendChild(messageDiv);
                    chatArea.scrollTop = chatArea.scrollHeight;
                } else {
                    addMessage(`❌ ${result.error || 'Operation failed'}`, false);
                }
            } catch (error) {
                addMessage('Error executing operation', false);
                console.error('Error:', error);
            }
        }
        
        // Focus input on load
        document.getElementById('userInput').focus();
    </script>
</body>
</html>
    '''
    return render_template_string(html_template)


@app.route('/crud/confirm', methods=['POST'])
def crud_confirm():
    """Prepare CRUD operation and request confirmation"""
    if not request.json:
        return jsonify({'success': False, 'error': 'Request must be JSON'}), 400
    
    operation = request.json.get('operation')  # create, read, update, delete
    storage = request.json.get('storage')  # sqlite, memory
    table = request.json.get('table')  # table name or 'items'
    data = request.json.get('data', {})
    
    if not operation or not storage:
        return jsonify({'success': False, 'error': 'Missing operation or storage'}), 400
    
    try:
        preview_html = ''
        operation_details = ''
        
        if storage == 'memory':
            # Memory operations on items dict
            if operation == 'create':
                global next_id
                preview_data = [{
                    'id': next_id,
                    'name': data.get('name', ''),
                    'description': data.get('description', ''),
                    'operation': 'CREATE'
                }]
                operation_details = f'Create new item in memory'
                preview_html = format_as_html_table(preview_data)
                
            elif operation == 'read':
                item_id = data.get('id')
                if item_id:
                    if int(item_id) in items:
                        preview_data = [items[int(item_id)]]
                    else:
                        return jsonify({'success': False, 'error': f'Item {item_id} not found'}), 404
                else:
                    preview_data = list(items.values())
                operation_details = f'Read {len(preview_data)} item(s) from memory'
                preview_html = format_as_html_table(preview_data)
                
            elif operation == 'update':
                item_id = int(data.get('id'))
                if item_id not in items:
                    return jsonify({'success': False, 'error': f'Item {item_id} not found'}), 404
                preview_data = [{
                    'id': item_id,
                    'name': data.get('name', items[item_id]['name']),
                    'description': data.get('description', items[item_id]['description']),
                    'operation': 'UPDATE'
                }]
                operation_details = f'Update item {item_id} in memory'
                preview_html = format_as_html_table(preview_data)
                
            elif operation == 'delete':
                item_id = int(data.get('id'))
                if item_id not in items:
                    return jsonify({'success': False, 'error': f'Item {item_id} not found'}), 404
                preview_data = [dict(items[item_id], operation='DELETE')]
                operation_details = f'Delete item {item_id} from memory'
                preview_html = format_as_html_table(preview_data)
                
        elif storage == 'sqlite':
            # SQLite operations
            conn = sqlite3.connect(DATABASE_FILE)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            if operation == 'create':
                if table == 'users':
                    preview_data = [{
                        'username': data.get('username', ''),
                        'email': data.get('email', ''),
                        'operation': 'CREATE'
                    }]
                elif table == 'products':
                    preview_data = [{
                        'name': data.get('name', ''),
                        'description': data.get('description', ''),
                        'price': data.get('price', 0.0),
                        'stock': data.get('stock', 0),
                        'operation': 'CREATE'
                    }]
                else:
                    conn.close()
                    return jsonify({'success': False, 'error': f'Unsupported table: {table}'}), 400
                operation_details = f'Create new record in {table}'
                preview_html = format_as_html_table(preview_data)
                
            elif operation == 'read':
                record_id = data.get('id')
                if record_id:
                    cursor.execute(f'SELECT * FROM {table} WHERE id = ?', (record_id,))
                    rows = cursor.fetchall()
                    if not rows:
                        conn.close()
                        return jsonify({'success': False, 'error': f'Record {record_id} not found'}), 404
                else:
                    cursor.execute(f'SELECT * FROM {table}')
                    rows = cursor.fetchall()
                preview_data = [dict(row) for row in rows]
                operation_details = f'Read {len(preview_data)} record(s) from {table}'
                preview_html = format_as_html_table(preview_data)
                
            elif operation == 'update':
                record_id = data.get('id')
                if not record_id:
                    conn.close()
                    return jsonify({'success': False, 'error': 'ID required for update'}), 400
                cursor.execute(f'SELECT * FROM {table} WHERE id = ?', (record_id,))
                row = cursor.fetchone()
                if not row:
                    conn.close()
                    return jsonify({'success': False, 'error': f'Record {record_id} not found'}), 404
                # Merge existing data with updates
                preview_dict = dict(row)
                preview_dict.update(data)
                preview_dict['operation'] = 'UPDATE'
                preview_data = [preview_dict]
                operation_details = f'Update record {record_id} in {table}'
                preview_html = format_as_html_table(preview_data)
                
            elif operation == 'delete':
                record_id = data.get('id')
                if not record_id:
                    conn.close()
                    return jsonify({'success': False, 'error': 'ID required for delete'}), 400
                cursor.execute(f'SELECT * FROM {table} WHERE id = ?', (record_id,))
                row = cursor.fetchone()
                if not row:
                    conn.close()
                    return jsonify({'success': False, 'error': f'Record {record_id} not found'}), 404
                preview_dict = dict(row)
                preview_dict['operation'] = 'DELETE'
                preview_data = [preview_dict]
                operation_details = f'Delete record {record_id} from {table}'
                preview_html = format_as_html_table(preview_data)
                
            conn.close()
        
        # Generate confirmation token
        token = uuid.uuid4().hex
        pending_confirmations[token] = {
            'operation': operation,
            'storage': storage,
            'table': table,
            'data': data
        }
        
        return jsonify({
            'success': True,
            'token': token,
            'operation_details': operation_details,
            'preview_html': preview_html,
            'requires_confirmation': True
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/crud/execute', methods=['POST'])
def crud_execute():
    """Execute confirmed CRUD operation"""
    if not request.json or 'token' not in request.json:
        return jsonify({'success': False, 'error': 'Confirmation token required'}), 400
    
    token = request.json['token']
    confirm = request.json.get('confirm', False)
    
    if token not in pending_confirmations:
        return jsonify({'success': False, 'error': 'Invalid or expired token'}), 400
    
    pending = pending_confirmations.pop(token)
    
    if not confirm:
        return jsonify({'success': True, 'message': 'Operation cancelled'}), 200
    
    try:
        operation = pending['operation']
        storage = pending['storage']
        table = pending['table']
        data = pending['data']
        result_html = ''
        
        if storage == 'memory':
            global next_id
            if operation == 'create':
                item = {
                    'id': next_id,
                    'name': data.get('name', ''),
                    'description': data.get('description', ''),
                    'created_at': datetime.now().isoformat(),
                    'updated_at': datetime.now().isoformat()
                }
                items[next_id] = item
                next_id += 1
                result_html = format_as_html_table([item])
                message = f'✅ Created item {item["id"]} in memory'
                
            elif operation == 'read':
                item_id = data.get('id')
                if item_id:
                    result_data = [items[int(item_id)]]
                else:
                    result_data = list(items.values())
                result_html = format_as_html_table(result_data)
                message = f'✅ Retrieved {len(result_data)} item(s) from memory'
                
            elif operation == 'update':
                item_id = int(data.get('id'))
                if 'name' in data:
                    items[item_id]['name'] = data['name']
                if 'description' in data:
                    items[item_id]['description'] = data['description']
                items[item_id]['updated_at'] = datetime.now().isoformat()
                result_html = format_as_html_table([items[item_id]])
                message = f'✅ Updated item {item_id} in memory'
                
            elif operation == 'delete':
                item_id = int(data.get('id'))
                deleted = items.pop(item_id)
                result_html = format_as_html_table([deleted])
                message = f'✅ Deleted item {item_id} from memory'
                
        elif storage == 'sqlite':
            conn = sqlite3.connect(DATABASE_FILE)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            if operation == 'create':
                if table == 'users':
                    cursor.execute(
                        'INSERT INTO users (username, email) VALUES (?, ?)',
                        (data.get('username'), data.get('email'))
                    )
                elif table == 'products':
                    cursor.execute(
                        'INSERT INTO products (name, description, price, stock) VALUES (?, ?, ?, ?)',
                        (data.get('name'), data.get('description'), data.get('price', 0.0), data.get('stock', 0))
                    )
                conn.commit()
                cursor.execute(f'SELECT * FROM {table} WHERE id = ?', (cursor.lastrowid,))
                row = cursor.fetchone()
                result_html = format_as_html_table([dict(row)])
                message = f'✅ Created record {cursor.lastrowid} in {table}'
                
            elif operation == 'read':
                record_id = data.get('id')
                if record_id:
                    cursor.execute(f'SELECT * FROM {table} WHERE id = ?', (record_id,))
                else:
                    cursor.execute(f'SELECT * FROM {table}')
                rows = cursor.fetchall()
                result_html = format_as_html_table([dict(row) for row in rows])
                message = f'✅ Retrieved {len(rows)} record(s) from {table}'
                
            elif operation == 'update':
                record_id = data.get('id')
                # Build dynamic update query
                update_fields = [k for k in data.keys() if k != 'id']
                set_clause = ', '.join([f'{field} = ?' for field in update_fields])
                values = [data[field] for field in update_fields] + [record_id]
                cursor.execute(f'UPDATE {table} SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?', values)
                conn.commit()
                cursor.execute(f'SELECT * FROM {table} WHERE id = ?', (record_id,))
                row = cursor.fetchone()
                result_html = format_as_html_table([dict(row)])
                message = f'✅ Updated record {record_id} in {table}'
                
            elif operation == 'delete':
                record_id = data.get('id')
                cursor.execute(f'SELECT * FROM {table} WHERE id = ?', (record_id,))
                row = cursor.fetchone()
                deleted_data = dict(row)
                cursor.execute(f'DELETE FROM {table} WHERE id = ?', (record_id,))
                conn.commit()
                result_html = format_as_html_table([deleted_data])
                message = f'✅ Deleted record {record_id} from {table}'
                
            conn.close()
        
        return jsonify({
            'success': True,
            'message': message,
            'result_html': result_html,
            'operation': operation
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/chat', methods=['POST'])
def chat_process():
    """Process natural language request through the chatbot"""
    
    if not request.json or 'message' not in request.json:
        return jsonify({
            'success': False,
            'error': 'Request must be JSON with "message" field'
        }), 400
    
    user_message = request.json['message'].strip()
    
    if not user_message:
        return jsonify({
            'success': False,
            'error': 'Message cannot be empty'
        }), 400
    
    # Process the request through chatbot
    intent = chatbot.process_request(user_message)
    
    # Handle different operation statuses
    if intent['status'] == 'needs_input' or intent['status'] == 'needs_clarification':
        return jsonify({
            'success': True,
            'response': intent['message'],
            'intent': intent,
            'action_required': True
        }), 200
    
    # Execute CRUD operations based on intent
    if intent['status'] == 'ready':
        operation = intent['operation']
        
        if operation == 'create':
            # Execute CREATE
            global next_id
            item = {
                'id': next_id,
                'name': intent['data']['name'],
                'description': intent['data']['description'],
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            items[next_id] = item
            next_id += 1
            
            return jsonify({
                'success': True,
                'response': f"✅ Successfully created item '{item['name']}'!",
                'result': item,
                'operation': 'create'
            }), 201
        
        elif operation == 'read':
            # Execute READ
            if intent['target'] == 'all':
                return jsonify({
                    'success': True,
                    'response': f"📋 Found {len(items)} item(s):",
                    'result': {
                        'count': len(items),
                        'items': list(items.values())
                    },
                    'operation': 'read'
                }), 200
            else:
                item_id = intent['item_id']
                if item_id in items:
                    return jsonify({
                        'success': True,
                        'response': f"✅ Found item {item_id}:",
                        'result': items[item_id],
                        'operation': 'read'
                    }), 200
                else:
                    return jsonify({
                        'success': False,
                        'response': f"❌ Item {item_id} not found.",
                        'operation': 'read'
                    }), 404
        
        elif operation == 'update':
            # Execute UPDATE
            item_id = intent['item_id']
            if item_id not in items:
                return jsonify({
                    'success': False,
                    'response': f"❌ Item {item_id} not found.",
                    'operation': 'update'
                }), 404
            
            # Update fields
            for field, value in intent['data'].items():
                items[item_id][field] = value
            items[item_id]['updated_at'] = datetime.now().isoformat()
            
            return jsonify({
                'success': True,
                'response': f"✅ Successfully updated item {item_id}!",
                'result': items[item_id],
                'operation': 'update'
            }), 200
        
        elif operation == 'delete':
            # Execute DELETE
            item_id = intent['item_id']
            if item_id not in items:
                return jsonify({
                    'success': False,
                    'response': f"❌ Item {item_id} not found.",
                    'operation': 'delete'
                }), 404
            
            deleted_item = items.pop(item_id)
            return jsonify({
                'success': True,
                'response': f"✅ Successfully deleted item {item_id}!",
                'result': deleted_item,
                'operation': 'delete'
            }), 200
    
    # Handle help and other responses
    if intent['operation'] == 'help':
        return jsonify({
            'success': True,
            'response': intent['message'],
            'examples': intent.get('examples', {}),
            'operation': 'help'
        }), 200
    
    # Default response
    return jsonify({
        'success': True,
        'response': intent.get('message', 'Request processed'),
        'intent': intent
    }), 200


@app.route('/items', methods=['GET'])
def get_items():
    """Read - Get all items"""
    return jsonify({
        'success': True,
        'count': len(items),
        'items': list(items.values())
    }), 200


@app.route('/items/<int:item_id>', methods=['GET'])
def get_item(item_id):
    """Read - Get a specific item by ID"""
    if item_id not in items:
        return jsonify({
            'success': False,
            'error': 'Item not found'
        }), 404
    
    return jsonify({
        'success': True,
        'item': items[item_id]
    }), 200


@app.route('/items', methods=['POST'])
def create_item():
    """Create - Add a new item"""
    global next_id
    
    # Validate request data
    if not request.json:
        return jsonify({
            'success': False,
            'error': 'Request must be JSON'
        }), 400
    
    if 'name' not in request.json:
        return jsonify({
            'success': False,
            'error': 'Name is required'
        }), 400
    
    # Create new item
    item = {
        'id': next_id,
        'name': request.json['name'],
        'description': request.json.get('description', ''),
        'created_at': datetime.now().isoformat(),
        'updated_at': datetime.now().isoformat()
    }
    
    items[next_id] = item
    next_id += 1
    
    return jsonify({
        'success': True,
        'message': 'Item created successfully',
        'item': item
    }), 201


@app.route('/items/<int:item_id>', methods=['PUT'])
def update_item(item_id):
    """Update - Modify an existing item"""
    if item_id not in items:
        return jsonify({
            'success': False,
            'error': 'Item not found'
        }), 404
    
    if not request.json:
        return jsonify({
            'success': False,
            'error': 'Request must be JSON'
        }), 400
    
    # Update item fields
    if 'name' in request.json:
        items[item_id]['name'] = request.json['name']
    if 'description' in request.json:
        items[item_id]['description'] = request.json['description']
    
    items[item_id]['updated_at'] = datetime.now().isoformat()
    
    return jsonify({
        'success': True,
        'message': 'Item updated successfully',
        'item': items[item_id]
    }), 200


@app.route('/items/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    """Delete - Remove an item"""
    if item_id not in items:
        return jsonify({
            'success': False,
            'error': 'Item not found'
        }), 404
    
    deleted_item = items.pop(item_id)
    
    return jsonify({
        'success': True,
        'message': 'Item deleted successfully',
        'item': deleted_item
    }), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


if __name__ == '__main__':
    print("Starting Flask CRUD API with Chatbot...")
    print("API will be available at: http://127.0.0.1:5000")
    print("Chatbot interface at: http://127.0.0.1:5000/chat")
    print("Press CTRL+C to stop the server")
    app.run(debug=True, host='127.0.0.1', port=5000)
