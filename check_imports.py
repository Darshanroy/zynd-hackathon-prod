import os
import sys

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    print("Checking imports...")
    from src.graph import app as graph_app
    print("[OK] src.graph imported successfully")
    
    from src.agents.base import llm
    print(f"[OK] src.agents.base.llm: {type(llm).__name__}")
    
    from src.agents.conversation_agent import conversation_graph
    print("[OK] src.agents.conversation_agent imported successfully")
    
    from src.agents.policy_navigator import policy_navigator_graph
    print("[OK] src.agents.policy_navigator imported successfully")
    
    from src.agents.eligibility_verification import eligibility_graph
    print("[OK] src.agents.eligibility_verification imported successfully")
    
    from src.agents.benefits_matching import benefits_graph
    print("[OK] src.agents.benefits_matching imported successfully")
    
    from src.agents.advocacy_agent import advocacy_graph
    print("[OK] src.agents.advocacy_agent imported successfully")
    
    print("\nAll core components imported successfully! Reorganization complete.")
    
except Exception as e:
    print(f"\n[ERROR] Import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
