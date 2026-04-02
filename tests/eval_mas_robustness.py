import os
import sys
import unittest
from langchain_core.messages import HumanMessage
import json

# Ensure project root is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.graph import app as graph_app
from src.state.state import AgentState

class TestMASRobustness(unittest.TestCase):
    """
    Automated functional tests for the Multi-Agent System (MAS) Coordination.
    """
    
    def test_relevance_blocking(self):
        """Verify that non-civic queries are blocked by the Orchestrator."""
        print("\n[Test] Verifying Out-of-Scope (Relevance) Guard...")
        
        # Non-civic query
        input_text = "How do I write a Python function to sort a list?"
        inputs = {
            "input_text": input_text,
            "messages": [HumanMessage(content=input_text)],
            "language": "en"
        }
        
        # Invoke Graph
        try:
            result = graph_app.invoke(inputs)
            intent = result.get("current_intent")
            
            print(f"✅ Resulting Intent: {intent}")
            # Should be routed to OUT_OF_SCOPE then conversation_agent
            self.assertEqual(intent, "OUT_OF_SCOPE", "Orchestrator failed to block non-civic query.")
        except Exception as e:
            self.fail(f"Coordination failure: {e}")

    def test_coordination_handoff(self):
        """Verify that a policy-related query handsoff to Policy Agent."""
        print("\n[Test] Verifying Policy Navigator handoff...")
        
        input_text = "Tell me about the PM-KISAN yojana details."
        inputs = {
            "input_text": input_text,
            "messages": [HumanMessage(content=input_text)],
            "language": "en"
        }
        
        # Invoke Graph
        result = graph_app.invoke(inputs)
        intent = result.get("current_intent")
        
        print(f"✅ Resulting Intent: {intent}")
        # Should be POLICY_INTERPRETER or equivalent
        self.assertIn("POLICY", intent.upper(), "Orchestrator failed to route to Policy.")

    def test_eligibility_coordination(self):
        """Verify that a specific eligibility check handsoff correctly."""
        print("\n[Test] Verifying Eligibility Agent handoff...")
        
        input_text = "Am I eligible for PM-KISAN if I own 1 hectare of land?"
        inputs = {
            "input_text": input_text,
            "messages": [HumanMessage(content=input_text)],
            "language": "en",
            "user_profile": {"age": 45, "location": "Bihar", "annual_income": 50000}
        }
        
        # Invoke Graph
        result = graph_app.invoke(inputs)
        intent = result.get("current_intent")
        
        print(f"✅ Resulting Intent: {intent}")
        self.assertIn("ELIGIBILITY", intent.upper(), "Orchestrator failed to route to Eligibility.")

if __name__ == "__main__":
    unittest.main()
