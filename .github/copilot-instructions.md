# AI Agent Instructions for CRUD Chatbot API

## Project Overview
Flask-based REST API with dual interfaces: traditional CRUD endpoints AND a conversational NLP chatbot that interprets natural language into CRUD operations. In-memory data store (`items` dict) for REST endpoints, SQLite (`app_database.db`) for cart/user features. Single-file architecture prioritized for simplicity.

## Architecture & Data Flow

**Core Components:**
- [app.py](../app.py): Flask server, REST endpoints, chatbot orchestration, DB initialization, embedded HTML UI
- [chatbot.py](../chatbot.py): `CRUDChatbot` class - regex-based NLP processor for intent recognition
- [test_chatbot.py](../test_chatbot.py): Demo script showing conversation patterns
- [verify_db.py](../verify_db.py): Database schema inspector

**Data Flow:** User → `/chat` POST endpoint → `CRUDChatbot.process_request()` → Intent parsing → Execute CRUD on `items` dict → JSON response with `response` (message) + `result` (data)

**Storage Model:**
- In-memory: `items` dict (id → item), `next_id` counter for REST operations
- SQLite: `users`, `products`, `carts`, `cart_items` tables with foreign key constraints (PRAGMA enabled)

## Critical Patterns

### 1. Chatbot Intent Processing
The `CRUDChatbot` class uses **regex pattern matching** (not ML) with these operations:
```python
# Intent → Status → Action flow
'ready' → Execute CRUD immediately
'needs_input' → Prompt for missing data (name, item_id, fields)
'needs_clarification' → Ask user to rephrase
```
**Pattern:** Intent methods (`_process_create`, `_process_read`, etc.) return structured dicts with `operation`, `status`, `data`/`item_id`, and `message`. See [chatbot.py lines 118-190](../chatbot.py#L118-L190).

### 2. Dual API Design
Same data accessible via:
- **REST:** `/items`, `/items/<id>` (POST/GET/PUT/DELETE) - traditional JSON
- **Chatbot:** `/chat` POST `{"message": "create item Laptop"}` - executes same CRUD on `items` dict

**When adding features:** Implement CRUD logic in traditional endpoints first, then add chatbot intent patterns.

### 3. Response Format Convention
All endpoints return:
```json
{
  "success": true/false,
  "response": "Human-readable message",
  "result": {...},  // Actual data
  "operation": "create|read|update|delete"
}
```
Status codes: 200 (success), 201 (created), 404 (not found), 400 (bad request), 500 (server error)

## Development Workflows

### Running & Testing
```powershell
# Start server
python app.py  # Runs on http://127.0.0.1:5000

# Verify database schema
python verify_db.py  # Shows tables, row counts, schema

# Test chatbot conversations
python test_chatbot.py  # Runs demo scenarios

# Health check endpoint
curl http://127.0.0.1:5000/db/health  # Or Invoke-WebRequest on Windows
```

### Database Initialization
`init_database()` runs at startup (line 17 in [app.py](../app.py#L17)). Creates/migrates schema with foreign keys enabled. Tables: `users`, `products`, `carts`, `cart_items` with indexes on foreign keys.

### Adding New Intents
1. Add regex patterns to `CRUDChatbot.__init__` (e.g., `self.search_patterns`)
2. Create `_process_search()` method returning intent dict
3. Add operation case in `process_request()`
4. Implement CRUD logic in `/chat` POST handler (line 520 in [app.py](../app.py#L520))

## Project Conventions

### Naming & Structure
- **Single-file UI:** HTML template embedded as string in [app.py](../app.py#L180-L415) for zero-dependency deployment
- **Global state:** `items` dict and `next_id` counter are module-level globals (acceptable for this project's scope)
- **Timestamp format:** `datetime.now().isoformat()` for `created_at`/`updated_at`

### Regex Extraction Pattern
Field extraction uses flexible patterns in `_extract_field()`:
```python
# Matches: "name: Laptop", "name is Laptop", "name = Laptop"
pattern = rf'{keyword}\s*(?:is|:|=)?\s*["\']?([^"\']+?)["\']?'
```
**When adding fields:** Follow this pattern for consistent parsing.

### Testing Philosophy
`test_chatbot.py` uses **conversational scenarios** not unit tests. Shows example phrases users might say. Run after changes to verify intent recognition.

## Integration Points

### Web UI ↔ Backend
JavaScript in HTML template calls `/chat` POST endpoint. Key function: `sendMessage()` (line 445 in [app.py](../app.py#L445)) sends `{"message": "..."}`, displays `response` and `result` in chat bubbles.

### Database Tables (SQLite)
- **Foreign keys:** `PRAGMA foreign_keys = ON` required (line 27 in [app.py](../app.py#L27))
- **Cart relationships:** `users` ← `carts` ← `cart_items` → `products` (many-to-many via junction table)
- **Unique constraints:** `cart_items(cart_id, product_id)` prevents duplicate entries

## Common Modifications

**Add new chatbot capability:**
1. Update pattern lists in `CRUDChatbot.__init__`
2. Add `_process_<operation>()` method
3. Handle in `/chat` endpoint's operation switch (line 545 in [app.py](../app.py#L545))

**Change data model:**
- Modify `items` structure creation (line 550 in [app.py](../app.py#L550))
- Update database schema in `init_database()` (line 20 in [app.py](../app.py#L20))

**Customize UI:** Edit HTML template string starting at line 180 in [app.py](../app.py#L180)

## Key Files Reference
- Main logic: [app.py](../app.py) (764 lines)
- Intent processor: [chatbot.py](../chatbot.py) (293 lines)
- Usage examples: [CHATBOT_GUIDE.md](../CHATBOT_GUIDE.md), [QUICK_START.md](../QUICK_START.md)
- Test suite: [test_chatbot.py](../test_chatbot.py) (conversational demos)
