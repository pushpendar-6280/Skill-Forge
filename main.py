"""Entry point: python main.py"""
from skillforge.ui import App

if __name__ == "__main__":
    try:
        App().run()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
