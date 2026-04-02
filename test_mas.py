import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

from src.graph import app as graph_app
from langchain_core.messages import HumanMessage

print("Testing MAS Routing for: 'Tell me about PM KISAN'")
state = {
    "messages": [HumanMessage(content="Tell me about PM KISAN")],
    "language": "en",
    "user_profile": {}
}

try:
    response = graph_app.invoke(state, {"configurable": {"thread_id": "test_123"}})
    print("\n--- TEST SUCCESS ---")
    print("Final Intent Result:", response.get("current_intent"))
    for msg in response.get("messages", []):
        if hasattr(msg, 'type') and msg.type == 'ai':
            print("Response:", msg.content[:200] + "...")
except Exception as e:
    print(f"\n--- TEST FAILED ---")
    print(f"Error: {e}")
