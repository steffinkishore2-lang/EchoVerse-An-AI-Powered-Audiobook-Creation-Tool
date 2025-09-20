import tkinter as tk
import threading
import queue
import pyttsx3
import pythoncom

# Queue for text-to-speak
speech_queue = queue.Queue()
voices_queue = queue.Queue()

# Worker thread for TTS
def tts_worker():
    pythoncom.CoInitialize()  # Initialize COM in this thread
    engine = pyttsx3.init()   # Engine must be created here
    voices = engine.getProperty('voices')
    voices_queue.put(voices)  # Send voices to main thread

    while True:
        text, voice_id = speech_queue.get()
        if text is None:
            break
        engine.setProperty('voice', voice_id)
        engine.say(text)
        engine.runAndWait()
        speech_queue.task_done()

# Start worker thread
threading.Thread(target=tts_worker, daemon=True).start()

# GUI setup
root = tk.Tk()
root.title("Voice Narration Dashboard")
root.geometry("500x450")

tk.Label(root, text="Enter text below to narrate:", font=("Arial", 14)).pack(pady=10)
text_box = tk.Text(root, height=8, width=50)
text_box.pack(pady=10)

voice_var = tk.StringVar()
voices = voices_queue.get()  # Wait for worker to provide voices
voice_names = [v.name for v in voices]
voice_var.set(voice_names[0])
tk.OptionMenu(root, voice_var, *voice_names).pack(pady=5)

def narrate_text():
    text = text_box.get("1.0", "end-1c").strip()
    if text:
        selected_voice_name = voice_var.get()
        voice_id = next(v.id for v in voices if v.name == selected_voice_name)
        speech_queue.put((text, voice_id))
        print(f"Queued text: {text}")

tk.Button(root, text="Narrate", font=("Arial", 12), command=narrate_text).pack(pady=10)

def on_close():
    speech_queue.put((None, None))
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_close)
root.mainloop()
