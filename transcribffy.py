import json
import wave
import threading
from datetime import datetime
from tkinter import Tk, scrolledtext, Button, END, WORD
import speech_recognition as sr

class RealTimeTranscriptionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Real-Time Speech-to-Text with Speaker Recognition")

        # Text display
        self.transcription_display = scrolledtext.ScrolledText(root, width=70, height=20, wrap=WORD)
        self.transcription_display.pack(padx=10, pady=10)

        # Buttons
        self.start_button = Button(root, text="Start Transcription", command=self.start_transcription)
        self.start_button.pack(pady=5)

        self.stop_button = Button(root, text="Stop Transcription", command=self.stop_transcription, state="disabled")
        self.stop_button.pack(pady=5)

        # Variables
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.transcribing = False
        self.speaker_label = 1
        self.transcriptions = []
        self.audio_frames = []

        # Filenames
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.audio_filename = f"recording_{timestamp}.wav"
        self.json_filename = f"transcription_{timestamp}.json"

    def start_transcription(self):
        """Start real-time transcription."""
        self.transcription_display.insert(END, "Starting transcription...\n")
        self.transcription_display.yview(END)

        try:
            # Calibrate microphone for ambient noise
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                self.transcription_display.insert(END, "Microphone calibrated. You may start speaking...\n")
                self.transcription_display.yview(END)

            self.transcribing = True
            self.start_button.config(state="disabled")
            self.stop_button.config(state="normal")

            # Start transcription thread
            threading.Thread(target=self.transcription_thread).start()
        except Exception as e:
            self.transcription_display.insert(END, f"Error starting transcription: {e}\n")
            self.transcription_display.yview(END)

    def stop_transcription(self):
        """Stop real-time transcription."""
        self.transcribing = False
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.save_transcriptions()
        self.transcription_display.insert(END, "Transcription stopped.\n")
        self.transcription_display.yview(END)

    def transcription_thread(self):
        """Thread to handle real-time transcription."""
        while self.transcribing:
            try:
                with self.microphone as source:
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                    text = self.recognizer.recognize_google(audio)
                    speaker = f"Speaker {self.speaker_label}"
                    self.transcription_display.insert(END, f"{speaker}: {text}\n")
                    self.transcription_display.yview(END)

                    # Save transcription
                    self.transcriptions.append({"speaker": speaker, "text": text})

                    # Toggle speaker label
                    self.speaker_label = 1 if self.speaker_label == 2 else 2
            except sr.WaitTimeoutError:
                self.transcription_display.insert(END, "Listening timeout. Waiting for input...\n")
                self.transcription_display.yview(END)
            except sr.UnknownValueError:
                self.transcription_display.insert(END, "Could not understand audio. Try again.\n")
                self.transcription_display.yview(END)
            except Exception as e:
                self.transcription_display.insert(END, f"Error during transcription: {e}\n")
                self.transcription_display.yview(END)

    def save_transcriptions(self):
        """Save transcriptions to a JSON file."""
        try:
            with open(self.json_filename, 'w') as jf:
                json.dump(self.transcriptions, jf, indent=4)
            self.transcription_display.insert(END, f"Transcriptions saved as {self.json_filename}\n")
            self.transcription_display.yview(END)
        except Exception as e:
            self.transcription_display.insert(END, f"Error saving transcriptions: {e}\n")
            self.transcription_display.yview(END)

def create_gui():
    """Initialize the GUI."""
    root = Tk()
    app = RealTimeTranscriptionApp(root)
    root.mainloop()

if __name__ == "__main__":
    create_gui()
