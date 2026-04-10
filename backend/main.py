from fastapi import FastAPI, UploadFile, File, HTTPException
import shutil
import os
import uuid
import uvicorn

# --- STEP 1: ADD THE FFMPEG PATH FIX (Essential for your Lenovo/Windows) ---
ffmpeg_path = r"C:\Users\lenovo\AppData\Local\ffmpegio\ffmpeg-downloader\ffmpeg\bin"
os.environ["PATH"] += os.pathsep + ffmpeg_path

# Import the logic we built
import ingesters
from resolution import run_entity_resolution

app = FastAPI(title="Intelligent Clinical Data Integration Platform")

# In-memory "Master Patient Index" (MPI)
mpi_database = []

# --- Helper Function ---
def save_temp_file(upload_file: UploadFile) -> str:
    temp_path = f"temp_{uuid.uuid4()}_{upload_file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
    return temp_path

# --- Endpoints ---

@app.get("/")
def read_root():
    return {
        "message": "Doctor-Patient Audio Pipeline API is running!",
        "status": "Online",
        "mpi_size": len(mpi_database)
    }

@app.post("/ingest/csv")
async def api_ingest_csv(file: UploadFile = File(...)):
    temp_path = save_temp_file(file)
    try:
        raw_records = ingesters.ingest_csv(temp_path)
        processing_results = []

        for record in raw_records:
            resolution = run_entity_resolution(record, mpi_database)
            if resolution["new_patient"]:
                mpi_database.append(record)
                processing_results.append({"name": record.get('last_name', 'Unknown'), "status": "new_record_created"})
            else:
                processing_results.append({"name": record.get('last_name', 'Unknown'), "status": "processed"})

        return {"status": "success", "summary": processing_results, "mpi_size": len(mpi_database)}
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

@app.post("/ingest/voice")
async def api_ingest_voice(file: UploadFile = File(...)):
    temp_path = save_temp_file(file)
    try:
        # This calls your Whisper + NER pipeline
        fhir_bundle = ingesters.ingest_voice(temp_path)
        
        # Simple extraction logic for the resolution engine
        patient_record = next(item['resource'] for item in fhir_bundle['entry'] if item['resource']['resourceType'] == 'Patient')
        
        simplified_record = {
            "first_name": patient_record['name'][0].get('given', ['Unknown'])[0],
            "last_name": patient_record['name'][0].get('family', 'Extracted'),
            "dob": patient_record.get('birthDate', "1985-01-01")
        }

        resolution = run_entity_resolution(simplified_record, mpi_database)
        return {"transcript_data": fhir_bundle, "resolution_outcome": resolution}
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

@app.get("/mpi")
async def get_mpi():
    return {"total_patients": len(mpi_database), "records": mpi_database}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)