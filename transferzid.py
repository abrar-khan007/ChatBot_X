import os
import json
import threading
import time
import pyaudio
import numpy as np
from tkinter import Tk, scrolledtext, Button, END, WORD, messagebox
import speech_recognition as sr
from datetime import datetime
import logging
import wave
import librosa

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

class RealTimeTranscriptionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Real-Time Speech-to-Text with Speaker Recognition")

        # UI Elements
        self.transcription_display = scrolledtext.ScrolledText(root, width=70, height=20, wrap=WORD)
        self.transcription_display.pack(padx=10, pady=10)

        self.start_button = Button(root, text="Start Transcription", command=self.start_transcription)
        self.start_button.pack(pady=5)

        self.stop_button = Button(root, text="Stop Transcription", command=self.stop_transcription, state="disabled")
        self.stop_button.pack(pady=5)

        # Variables for transcription
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.transcribing = False
        self.speaker_label = 1  # Toggle between Speaker 1 and 2
        self.audio_data = []
        self.sample_rate = 16000
        self.chunk_size = 1024
        self.audio_file = None

        # Ensure output directory exists
        self.output_dir = "transcription_output"
        os.makedirs(self.output_dir, exist_ok=True)

    def start_transcription(self):
        """Start real-time transcription."""
        self.transcription_display.insert(END, "Starting real-time transcription...\n")
        self.transcription_display.yview(END)

        self.transcribing = True
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")

        self.audio_file = os.path.join(
            self.output_dir, f"recording_{datetime.now().strftime('%Y%m%d%H%M%S')}.wav"
        )

        # Start the transcription thread
        threading.Thread(target=self.transcription_thread, daemon=True).start()

    def stop_transcription(self):
        """Stop real-time transcription."""
        self.transcribing = False
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.transcription_display.insert(END, "Transcription stopped.\n")
        self.transcription_display.yview(END)

    def transcription_thread(self):
        """Handle audio recording and transcription."""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source)
                self.transcription_display.insert(END, "Microphone calibrated. You may start speaking...\n")
                self.transcription_display.yview(END)

                while self.transcribing:
                    try:
                        audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                        text = self.recognizer.recognize_google(audio)
                        
                        # Mock speaker recognition
                        speaker = f"Speaker {self.speaker_label}"
                        self.transcription_display.insert(END, f"{speaker}: {text}\n")
                        self.transcription_display.yview(END)
                        
                        # Save audio data
                        self.audio_data.append(audio.get_raw_data())
                        
                        # Toggle speaker label for simplicity
                        self.speaker_label = 1 if self.speaker_label == 2 else 2

                    except sr.WaitTimeoutError:
                        self.transcription_display.insert(END, "Listening timed out. Awaiting input...\n")
                        self.transcription_display.yview(END)
                    except sr.UnknownValueError:
                        self.transcription_display.insert(END, "Could not understand the audio. Try again.\n")
                        self.transcription_display.yview(END)
                    except Exception as e:
                        logging.error(f"Error during transcription: {e}")
                        self.transcription_display.insert(END, f"Error: {e}\n")
                        self.transcription_display.yview(END)

        except Exception as e:
            logging.error(f"Microphone error: {e}")
            self.transcription_display.insert(END, f"Microphone error: {e}\n")
            self.transcription_display.yview(END)

        finally:
            self.save_audio_and_transcription()

    def save_audio_and_transcription(self):
        """Save recorded audio and transcription to files."""
        try:
            # Save audio to WAV file
            with wave.open(self.audio_file, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)  # 16-bit audio
                wf.setframerate(self.sample_rate)
                wf.writeframes(b''.join(self.audio_data))

            transcription_file = self.audio_file.replace(".wav", ".json")

            # Create a mock transcription with speaker labels
            transcription = [
                {"speaker": f"Speaker {self.speaker_label}", "text": "Mock transcription for this speaker."}
                for _ in range(len(self.audio_data))
            ]

            with open(transcription_file, 'w') as json_file:
                json.dump(transcription, json_file, indent=4)

            self.transcription_display.insert(
                END, f"Audio saved as {self.audio_file}\nTranscription saved as {transcription_file}\n"
            )
            self.transcription_display.yview(END)

        except Exception as e:
            logging.error(f"Error saving audio or transcription: {e}")
            self.transcription_display.insert(END, f"Error saving audio or transcription: {e}\n")
            self.transcription_display.yview(END)

def create_gui():
    """Initialize and run the GUI."""
    root = Tk()
    app = RealTimeTranscriptionApp(root)
    root.mainloop()


if __name__ == "__main__":
    create_gui()
