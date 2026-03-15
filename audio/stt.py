import os
import wave
import time
import threading
import numpy as np
import sounddevice as sd
import socket
from faster_whisper import WhisperModel

class AudioProcessor:
    def __init__(self, sample_rate=16000, channels=1):
        self.sample_rate = sample_rate
        self.channels = channels
        # Compute type 'int8' helps it run faster on CPUs
        print("Loading Whisper model (this may take a moment on first boot)...")
        self.model = WhisperModel("base.en", device="cpu", compute_type="int8")
        
        # Setup IPC Socket for Global Hotkey
        self.socket_path = "/tmp/local_assistant_trigger.sock"
        if os.path.exists(self.socket_path):
            try:
                os.remove(self.socket_path)
            except Exception:
                pass
        self.trigger_server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.trigger_server.bind(self.socket_path)
        self.trigger_server.listen(5)
        
    def wait_for_signal(self):
        conn, _ = self.trigger_server.accept()
        conn.recv(1024)
        conn.close()
        
    def record_audio_push_to_talk(self):
        """
        Records audio from the microphone using global hotkey via Unix socket.
        Saves it to a temporary WAV file and returns the path.
        """
        print(f"\n[INFO] Waiting for Global Hotkey to START recording...")
        self.wait_for_signal()
            
        print("🎙️ Listening... (Trigger hotkey again to STOP)")
        
        frames = []
        is_recording = True
        
        def callback(indata, frames_count, time_info, status):
            if status:
                pass # Suppress minor warnings for cleaner terminal output
            # indata is now directly an int16 array
            frames.append(indata.copy())
            
        def wait_for_stop():
            nonlocal is_recording
            self.wait_for_signal()
            is_recording = False

        # Start the thread that waits for the user to press ENTER again
        stop_thread = threading.Thread(target=wait_for_stop)
        stop_thread.daemon = True
        stop_thread.start()
            
        # Start the recording stream Requesting INT16 directly to prevent float overflows!
        stream = sd.InputStream(samplerate=self.sample_rate, 
                                channels=self.channels,
                                dtype='int16',
                                callback=callback)
        with stream:
            # Continue recording as long as thread is waiting
            while is_recording:
                time.sleep(0.05)
                
        print("✅ Finished recording.")
        
        # We need at least *some* audio data
        if len(frames) == 0:
            return None
            
        # Concatenate audio frames directly as int16
        audio_data = np.concatenate(frames, axis=0)
        
        # --- DEBUG: Let's check if the mic is actually picking up sound ---
        max_volume = np.max(np.abs(audio_data))
        print(f"🎤 [DEBUG] Max volume detected: {max_volume} (Scale is 0-32768 for int16)")
        
        # Save to a temporary WAV file for faster-whisper to process
        temp_wav = "temp_recording.wav"
        with wave.open(temp_wav, "wb") as wf:
            wf.setnchannels(self.channels)
            # 2 bytes per sample for 16-bit audio
            wf.setsampwidth(2) 
            wf.setframerate(self.sample_rate)
            # Write the raw int16 bytes
            wf.writeframes(audio_data.tobytes())
            
        return temp_wav

    def transcribe(self, audio_path):
        """
        Transcribes the given audio file using Faster Whisper.
        """
        if not audio_path or not os.path.exists(audio_path):
            return ""
            
        print("🤖 Thinking...")
        segments, info = self.model.transcribe(audio_path, beam_size=5)
        
        text = ""
        for segment in segments:
            text += segment.text + " "
            
        # Clean up the temporary file
        try:
            os.remove(audio_path)
        except Exception:
            pass
            
        return text.strip()
