import tkinter as tk
from tkinter import scrolledtext
import speech_recognition as sr
import threading

class SpeechToTextApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Speech to Text Transcriber")

       
        self.transcription_display = scrolledtext.ScrolledText(root, width=50, height=10, wrap=tk.WORD)
        self.transcription_display.pack(padx=10, pady=10)

      
        self.start_button = tk.Button(root, text="Start Recording", command=self.start_recording)
        self.start_button.pack(pady=10)

    def start_recording(self):
        threading.Thread(target=self.transcribe_audio, daemon=True).start()

    def transcribe_audio(self):
        recognizer = sr.Recognizer()

        with sr.Microphone() as source:
            self.transcription_display.insert(tk.END, "Listening...\n")
            self.transcription_display.yview(tk.END)
            recognizer.adjust_for_ambient_noise(source)  # Adjust for ambient noise
            while True:
                try:
                    audio = recognizer.listen(source, timeout=5)
                    self.transcription_display.insert(tk.END, "Listening...\n")
                    self.transcription_display.yview(tk.END)

                    # Recognize speech using Google's API
                    text = recognizer.recognize_google(audio)
                    self.transcription_display.insert(tk.END, f"{text}\n")
                    self.transcription_display.yview(tk.END)

                except sr.UnknownValueError:
                    self.transcription_display.insert(tk.END, "Sorry, I could not understand the audio.\n")
                    self.transcription_display.yview(tk.END)
                except sr.RequestError as e:
                    self.transcription_display.insert(tk.END, f"Could not request results; {e}\n")
                    self.transcription_display.yview(tk.END)
                except Exception as e:
                    self.transcription_display.insert(tk.END, f"Error: {str(e)}\n")
                    self.transcription_display.yview(tk.END)

def create_gui():
    window = tk.Tk()

    app = SpeechToTextApp(window)

    window.mainloop()

if __name__ == "__main__":
    create_gui()
