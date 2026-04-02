import os
import sys
import unittest

# Ensure project root is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

class TestSmoke(unittest.TestCase):
    """
    Basic sanity checks to ensure the application starts and imports work.
    """
    
    def test_flask_app_imports(self):
        """Test if src/app.py can be imported without error."""
        print("\n[Smoke] Checking Flask App imports...")
        try:
            from src.app import app
            self.assertIsNotNone(app)
            print("[OK] Flask App imported successfully.")
        except Exception as e:
            self.fail(f"Flask App import failed: {e}")

    def test_telegram_bot_imports(self):
        """Test if src/telegram_bot.py can be imported without error."""
        print("\n[Smoke] Checking Telegram Bot imports...")
        try:
            from src.telegram_bot import logger
            self.assertIsNotNone(logger)
            print("[OK] Telegram Bot imported successfully.")
        except Exception as e:
            self.fail(f"Telegram Bot import failed: {e}")

    def test_graph_compilation(self):
        """Test if the main workflow compiles successfully."""
        print("\n[Smoke] Checking LangGraph compilation...")
        try:
            from src.graph import app as graph_app
            self.assertIsNotNone(graph_app)
            print("[OK] LangGraph compiled successfully.")
        except Exception as e:
            self.fail(f"Graph compilation failed: {e}")

if __name__ == "__main__":
    unittest.main()
