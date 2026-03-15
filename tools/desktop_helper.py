import subprocess
import os
import shlex
from langchain_core.tools import tool

@tool
def open_application(app_name: str) -> str:
    """
    Opens a GUI application, program, or website on the user's computer.
    It runs the application in the background so the assistant can continue helping.
    Provide the name of the app (e.g., 'firefox', 'gnome-calculator') or a URL.
    """
    try:
        app_name = app_name.strip()
        
        if app_name.startswith("http://") or app_name.startswith("https://") or app_name.startswith("www."):
            subprocess.Popen(
                ["xdg-open", app_name],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True
            )
            return f"Successfully opened website: {app_name}"

        mappings = {
            "browser": "firefox",
            "chrome": "google-chrome",
            "calculator": "gnome-calculator",
            "terminal": "gnome-terminal",
            "console": "gnome-console",
            "file": "nautilus",
            "text editor": "gnome-text-editor",
            "gedit": "gedit",
            "system monitor": "gnome-system-monitor",
            "settings": "gnome-control-center",
            "control center": "gnome-control-center",
            "camera": "cheese",
            "music": "rhythmbox"
        }
        
        binary_name = app_name.lower()
        for key, value in mappings.items():
            if key in binary_name:
                binary_name = value
                break
        
        process = subprocess.Popen(
            shlex.split(binary_name),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True
        )
        return f"Successfully launched {binary_name} in the background."
    except FileNotFoundError:
        return f"Could not find an application named '{binary_name}' on the system."
    except Exception as e:
        return f"Error launching application: {str(e)}"
