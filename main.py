import sys
import argparse
from PySide6.QtWidgets import QApplication
import config
from database.database import Database
from assistant.assistant import JarvisAssistant
from gui.window import JarvisWindow


def run_cli_mode(assistant: JarvisAssistant):
    """Runs JARVIS in command-line interactive mode (without GUI)."""
    print(f"\n==========================================")
    print(f"   {config.APP_NAME} v{config.APP_VERSION} (CLI Mode)")
    print(f"==========================================\n")

    greeting = assistant.process_query("greeting", speak_output=True)
    print(f"JARVIS: {greeting}\n")

    while True:
        try:
            user_input = input("USER > ").strip()
            if not user_input:
                continue
            if user_input.lower() in ["exit", "quit", "bye", "shutdown"]:
                print("JARVIS: Shutting down systems. Goodbye, sir.")
                break

            response = assistant.process_query(user_input, speak_output=True)
            print(f"JARVIS > {response}\n")
        except (KeyboardInterrupt, EOFError):
            print("\nExiting JARVIS CLI mode.")
            break


def main():
    parser = argparse.ArgumentParser(description="JARVIS Desktop Assistant")
    parser.add_argument("--cli", action="store_true", help="Run JARVIS in CLI interactive mode")
    parser.add_argument("--test", type=str, help="Process a single test query and exit")
    args = parser.parse_args()

    # Initialize SQLite Database & Assistant Engine
    db = Database()
    assistant = JarvisAssistant(db=db)

    # If single test query flag passed
    if args.test:
        print(f"[TEST RUN] Query: '{args.test}'")
        response = assistant.process_query(args.test, speak_output=False)
        print(f"[TEST RUN] Response: '{response}'")
        return

    # If CLI mode requested
    if args.cli:
        run_cli_mode(assistant)
        return

    # Run PySide6 Desktop GUI Application
    app = QApplication(sys.argv)
    app.setApplicationName(config.APP_NAME)

    window = JarvisWindow(assistant=assistant)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
