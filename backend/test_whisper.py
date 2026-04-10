import whisper
import os
import sys

# MANUALLY ADDING THE NEW FFMPEG PATH
ffmpeg_path = r"C:\Users\lenovo\AppData\Local\ffmpegio\ffmpeg-downloader\ffmpeg\bin"
os.environ["PATH"] += os.pathsep + ffmpeg_path

def run_whisper_test(audio_path):
    print("--- Loading Whisper Model ---")
    # 'base' is good for your Intel Ultra 9
    model = whisper.load_model("base")
    
    if not os.path.exists(audio_path):
        print(f"Error: {audio_path} not found!")
        return

    print(f"--- Transcribing: {audio_path} ---")
    # fp16=False is crucial for CPU execution on Windows
    result = model.transcribe(audio_path, fp16=False)
    
    print("\n--- Transcription Output ---")
    print(result["text"])
    
    with open("transcription_output.txt", "w") as f:
        f.write(result["text"])
    print("\nSUCCESS! Check transcription_output.txt")

if __name__ == "__main__":
    # Ensure you are using the .mp3 we generated earlier
    run_whisper_test("doctor_note.mp3")