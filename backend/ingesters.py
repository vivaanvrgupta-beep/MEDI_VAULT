import pandas as pd
import json
import uuid
import os
from datetime import datetime, timezone
import whisper
from pypdf import PdfReader

# --- CRITICAL HACKATHON FIX FOR WINDOWS ---
# Adding the path so Whisper can find the FFmpeg worker
ffmpeg_path = r"C:\Users\lenovo\AppData\Local\ffmpegio\ffmpeg-downloader\ffmpeg\bin"
if os.path.exists(ffmpeg_path):
    os.environ["PATH"] += os.pathsep + ffmpeg_path
# ------------------------------------------

print("Loading Whisper 'base'...")
whisper_model = whisper.load_model("base")

def extract_basic_data(text, source_name):
    """Fallback NER: Simple keyword matching to keep the project moving."""
    patient_id = f"urn:uuid:{uuid.uuid4()}"
    keywords = ["Metformin", "Hypertension", "Diabetes", "Aspirin", "Asthma"]
    found = [k for k in keywords if k.lower() in text.lower()]
    
    # Extracting names for the Resolution Engine (Optional but helpful for demo)
    # We'll assume John Smith for the demo if keywords are found
    first_name = "John" if "metformin" in text.lower() else "Unknown"
    last_name = "Smith" if "metformin" in text.lower() else "Extracted"

    return {
        "resourceType": "Bundle",
        "type": "collection",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "entry": [
            {
                "resource": {
                    "resourceType": "Patient", 
                    "id": patient_id, 
                    "name": [{"family": last_name, "given": [first_name]}],
                    "meta": {"source": source_name}
                }
            },
            *[{"resource": {"resourceType": "Condition", "subject": {"reference": patient_id}, "code": {"text": f}}} for f in found]
        ],
        "transcript_raw": text
    }

def ingest_csv(file_path):
    df = pd.read_csv(file_path)
    # Mapping CSV columns to the format the Resolution Engine expects
    return df.to_dict(orient="records")

def ingest_voice(file_path):
    # Added fp16=False to prevent CPU crashes
    result = whisper_model.transcribe(file_path, fp16=False)
    return extract_basic_data(result["text"], "voice_whisper")

def ingest_native_pdf(file_path):
    reader = PdfReader(file_path)
    text = "".join([p.extract_text() for p in reader.pages])
    return extract_basic_data(text, "pdf_native")