import subprocess
import os

# Get the absolute path to the local_assistant directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# We are switching to the 'Amy' voice, which sounds highly professional and extremely natural.
VOICE_MODEL = os.path.join(BASE_DIR, "voices", "en_US-amy-medium.onnx")

def speak(text: str):
    """
    Synthesizes speech using Piper TTS.
    """
    print(f"Assistant 🗣️: {text}")
    
    # Check if the user has downloaded the model yet
    if not os.path.exists(VOICE_MODEL):
        print("[WARNING] Piper voice model not found! We will fallback to spd-say.")
        fallback(text)
        return
        
    try:
        # We pipe the text into Piper, and tell it to output to standard audio out (aplay).
        # We use aplay because it's built-in on Fedora and handles raw PCM audio streams beautifully.
        piper_cmd = [
            os.path.join(BASE_DIR, "venv", "bin", "piper"),
            "--model", VOICE_MODEL,
            "--output_raw"
        ]
        
        # We pipe the text to Piper, which pipes raw audio to aplay (Linux audio player)
        piper_process = subprocess.Popen(
            piper_cmd, 
            stdin=subprocess.PIPE, 
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL # Hide piper startup logs
        )
        
        # aplay reads the raw audio stream: 16-bit little-endian, 22050hz, 1 channel
        aplay_cmd = ["aplay", "-r", "22050", "-f", "S16_LE", "-t", "raw", "-c", "1", "-"]
        aplay_process = subprocess.Popen(
            aplay_cmd, 
            stdin=piper_process.stdout,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        # Send our text to Piper
        piper_process.stdin.write(text.encode('utf-8'))
        piper_process.stdin.close()
        
        # Wait for the audio to finish playing
        aplay_process.wait()
        
        # Properly close the stdout and wait for piper to terminate to prevent ResourceWarnings
        piper_process.stdout.close()
        piper_process.wait()
        
    except Exception as e:
        print(f"Error speaking with Piper: {e}")
        fallback(text)
        
def fallback(text: str):
    try:
        subprocess.run(["spd-say", "-t", "female1", text], check=False)
    except Exception as e:
        print(f"Fallback TTS failed: {e}")
