#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
import threading
import webbrowser

def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc

    # Ic
    # Open the login page in the browser when the dev server starts
    if "runserver" in sys.argv and os.environ.get("RUN_MAIN") != "true":
        threading.Timer(
            1.5,
            lambda: webbrowser.open("http://127.0.0.1:8000/accounts/login/"),
        ).start()
        
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
