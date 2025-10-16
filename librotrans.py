import os
import json
import threading
import time
import librosa
import numpy as np
import pyaudio
from tkinter import Tk, scrolledtext, Button, END, WORD
from speech_recognition import Recognizer, AudioData
from datetime import datetime
import logging
import wave

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

class LiveTranscriptionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Live Speech-to-Text and Streaming with Speaker Diarization")

        # UI Elements
        self.transcription_display = scrolledtext.ScrolledText(root, width=70, height=20, wrap=WORD)
        self.transcription_display.pack(padx=10, pady=10)

        self.start_button = Button(root, text="Start Live Transcription", command=self.start_live_transcription)
        self.start_button.pack(pady=5)

        self.stop_button = Button(root, text="Stop Live Transcription", command=self.stop_live_transcription, state="disabled")
        self.stop_button.pack(pady=5)

        # Audio and Transcription Variables
        self.audio_stream = None
        self.is_recording = False
        self.recognizer = Recognizer()
        self.audio_data = []
        self.sample_rate = 16000
        self.chunk_size = 1024
        self.audio_file = f"recording_{datetime.now().strftime('%Y%m%d%H%M%S')}.wav"
        self.transcription_file = self.audio_file.replace(".wav", ".json")

    def start_live_transcription(self):
        """Start live audio recording and transcription."""
        self.is_recording = True
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.transcription_display.insert(END, "Live transcription started...\n")
        self.transcription_display.yview(END)

        threading.Thread(target=self.record_and_transcribe).start()

    def stop_live_transcription(self):
        """Stop live transcription."""
        self.is_recording = False
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.transcription_display.insert(END, "Live transcription stopped.\n")
        self.transcription_display.yview(END)

    def record_and_transcribe(self):
        """Capture audio, perform transcription, and update UI."""
        pyaudio_instance = pyaudio.PyAudio()
        stream = pyaudio_instance.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self.chunk_size
        )

        self.audio_data = []
        try:
            while self.is_recording:
                data = stream.read(self.chunk_size)
                self.audio_data.append(data)

                # Convert audio to numpy array
                audio_np = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0

                # Extract features using librosa
                features = librosa.feature.mfcc(y=audio_np, sr=self.sample_rate, n_mfcc=13)

                # Mock transcription and speaker classification
                transcription, speaker = self.mock_transcription_and_classification(features)

                # Update UI with live transcription
                self.transcription_display.insert(END, f"{speaker}: {transcription}\n")
                self.transcription_display.yview(END)

        except Exception as e:
            logging.error(f"Error during transcription: {e}")
        finally:
            stream.stop_stream()
            stream.close()
            pyaudio_instance.terminate()
            self.save_audio_and_transcription()

    def mock_transcription_and_classification(self, features):
        """Mock transcription and speaker classification based on audio features."""
        # Random mock classification based on features for demonstration
        speaker = "Person 1" if np.mean(features) > 0 else "Person 2"
        transcription = "This is a mock transcription."
        return transcription, speaker

    def save_audio_and_transcription(self):
        """Save audio recording and transcription to files."""
        try:
            # Save audio to WAV file
            with wave.open(self.audio_file, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)  # 16-bit audio
                wf.setframerate(self.sample_rate)
                wf.writeframes(b''.join(self.audio_data))

            # Save mock transcription and speaker labels as JSON
            mock_transcription = [
                {"speaker": "Person 1", "text": "Mock transcription for Person 1."},
                {"speaker": "Person 2", "text": "Mock transcription for Person 2."}
            ]
            with open(self.transcription_file, 'w') as json_file:
                json.dump(mock_transcription, json_file, indent=4)

            logging.info(f"Audio saved as {self.audio_file}")
            logging.info(f"Transcription saved as {self.transcription_file}")
            self.transcription_display.insert(END, "Files saved successfully.\n")
            self.transcription_display.yview(END)

        except Exception as e:
            logging.error(f"Error saving files: {e}")
            self.transcription_display.insert(END, f"Error saving files: {e}\n")
            self.transcription_display.yview(END)


def create_gui():
    """Create and run the application GUI."""
    root = Tk()
    app = LiveTranscriptionApp(root)
    root.mainloop()


if __name__ == "__main__":
    create_gui()
