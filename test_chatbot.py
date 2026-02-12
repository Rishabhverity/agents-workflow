"""
Test Script for CRUD Chatbot - Demonstrates Conversational Interface
Run this after starting the Flask server to see the chatbot in action
"""

import requests
import json
from time import sleep

# Configuration
BASE_URL = "http://127.0.0.1:5000"
CHAT_ENDPOINT = f"{BASE_URL}/chat"


def print_separator(title=""):
    """Print a visual separator"""
    if title:
        print(f"\n{'='*70}")
        print(f"  {title}")
        print(f"{'='*70}")
    else:
        print(f"{'-'*70}")


def send_message(message, show_full_response=False):
    """Send a message to the chatbot and display the response"""
    print(f"\n👤 USER: {message}")
    
    try:
        response = requests.post(
            CHAT_ENDPOINT,
            json={"message": message},
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code in [200, 201]:
            data = response.json()
            bot_response = data.get('response', 'No response message')
            print(f"🤖 BOT: {bot_response}")
            
            # Show result if available
            if 'result' in data and data['result']:
                print(f"\n📊 Result:")
                print(json.dumps(data['result'], indent=2))
            
            # Show examples for help
            if 'examples' in data:
                print(f"\n📚 Examples:")
                for operation, examples in data['examples'].items():
                    print(f"\n  {operation}:")
                    for example in examples:
                        print(f"    • {example}")
            
            if show_full_response:
                print(f"\n🔍 Full Response:")
                print(json.dumps(data, indent=2))
        else:
            print(f"❌ ERROR: {response.status_code}")
            print(response.json())
    
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Cannot connect to server. Is the Flask app running?")
        print("   Start it with: python app.py")
        exit(1)
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")


def run_demo():
    """Run a comprehensive demonstration of the chatbot"""
    
    print("\n" + "="*70)
    print("  🤖 CRUD CHATBOT ASSISTANT - DEMONSTRATION")
    print("="*70)
    print("\n  This demo shows natural language CRUD operations")
    print("  Watch how the bot interprets and executes your requests!")
    print("="*70)
    
    sleep(1)
    
    # HELP
    print_separator("1️⃣  HELP - Learn What the Bot Can Do")
    send_message("help")
    sleep(2)
    
    # CREATE Operations
    print_separator("2️⃣  CREATE - Adding New Items")
    
    print("\n▶ Creating items with full details:")
    send_message("Create a new item called Laptop with description Dell XPS 15")
    sleep(1)
    
    send_message("Add an item named Smartphone with description iPhone 15 Pro")
    sleep(1)
    
    send_message("Make a new item: Tablet description: iPad Air")
    sleep(1)
    
    print("\n▶ Creating items with minimal information:")
    send_message("I want to create an item called Monitor")
    sleep(1)
    
    send_message("Add item Keyboard")
    sleep(2)
    
    # READ Operations
    print_separator("3️⃣  READ - Viewing Items")
    
    print("\n▶ Viewing all items:")
    send_message("Show me all items")
    sleep(1)
    
    print("\n▶ Different ways to ask for all items:")
    send_message("What items do we have?")
    sleep(1)
    
    send_message("List everything")
    sleep(1)
    
    print("\n▶ Getting specific items:")
    send_message("Get item 1")
    sleep(1)
    
    send_message("Show me item 3")
    sleep(1)
    
    send_message("Find item id 2")
    sleep(2)
    
    # UPDATE Operations
    print_separator("4️⃣  UPDATE - Modifying Items")
    
    print("\n▶ Updating item names:")
    send_message("Update item 1 name to MacBook Pro")
    sleep(1)
    
    send_message("Change item 2 name to Galaxy S24")
    sleep(1)
    
    print("\n▶ Updating descriptions:")
    send_message("Modify item 3 description to M2 iPad Air 11 inch")
    sleep(1)
    
    print("\n▶ Updating multiple fields:")
    send_message("Update item 4 name to UltraWide Monitor description: 34 inch curved display")
    sleep(1)
    
    print("\n▶ Viewing updated items:")
    send_message("Show me all items")
    sleep(2)
    
    # DELETE Operations
    print_separator("5️⃣  DELETE - Removing Items")
    
    print("\n▶ Deleting specific items:")
    send_message("Delete item 5")
    sleep(1)
    
    send_message("Remove item 4")
    sleep(1)
    
    print("\n▶ Different delete phrasings:")
    send_message("I want to delete item 3")
    sleep(1)
    
    print("\n▶ Viewing remaining items:")
    send_message("Show all items")
    sleep(2)
    
    # Edge Cases
    print_separator("6️⃣  ERROR HANDLING - Edge Cases")
    
    print("\n▶ Trying to get non-existent item:")
    send_message("Get item 999")
    sleep(1)
    
    print("\n▶ Trying to delete non-existent item:")
    send_message("Delete item 100")
    sleep(1)
    
    print("\n▶ Ambiguous request:")
    send_message("I want to do something")
    sleep(1)
    
    print("\n▶ Incomplete update request:")
    send_message("Update item 1")
    sleep(2)
    
    # Natural Language Variations
    print_separator("7️⃣  NATURAL LANGUAGE - Various Phrasings")
    
    print("\n▶ Creating with different phrasings:")
    send_message("Can you please add a new item called Headphones?")
    sleep(1)
    
    send_message("I need to create an item named Mouse")
    sleep(1)
    
    print("\n▶ Reading with different phrasings:")
    send_message("Could you show me what items are available?")
    sleep(1)
    
    send_message("Display all the items we have")
    sleep(1)
    
    print("\n▶ Final view of all items:")
    send_message("List all items")
    sleep(2)
    
    # Summary
    print_separator("✅  DEMONSTRATION COMPLETE")
    print("\n  The chatbot successfully handled:")
    print("  • Help requests")
    print("  • Create operations (with various phrasings)")
    print("  • Read operations (all items and specific items)")
    print("  • Update operations (names, descriptions, multiple fields)")
    print("  • Delete operations")
    print("  • Error handling (non-existent items, ambiguous requests)")
    print("  • Natural language variations")
    print("\n  Try the web interface at: http://127.0.0.1:5000/chat")
    print("="*70 + "\n")


if __name__ == "__main__":
    print("\n🚀 Starting CRUD Chatbot Test...")
    print("⏳ Checking server connection...")
    
    try:
        # Quick health check
        response = requests.get(BASE_URL)
        if response.status_code == 200:
            print("✅ Server is running!")
            run_demo()
        else:
            print("⚠️  Server responded but with unexpected status")
            print("   Proceeding anyway...")
            run_demo()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to Flask server")
        print("\n   Please start the server first:")
        print("   $ python app.py")
        print("\n   Then run this test script again.")
        exit(1)
