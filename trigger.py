import socket
import sys

def main():
    """
    This script simply pings the local assistant to wake up or stop recording.
    By binding this script to a global keyboard shortcut in Linux (like Ctrl+Space),
    you can trigger the AI from anywhere, bypassing Wayland's strict security.
    """
    try:
        client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        client.connect("/tmp/local_assistant_trigger.sock")
        client.sendall(b"TOGGLE\n")
        client.close()
    except Exception as e:
        print(f"Could not connect to assistant. Is main.py running? Error: {e}")

if __name__ == "__main__":
    main()
