
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import os
import uuid
import shutil

app = FastAPI(title="Clipmaster AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads", exist_ok=True)

@app.get("/")
def home():
    return {
        "message": "Clipmaster AI Backend is running!"
    }

@app.post("/upload")
async def upload_video(file: UploadFile = File(...)):
    allowed = (".mp4", ".mov", ".mkv", ".webm")

    if not file.filename.lower().endswith(allowed):
        return {"error": "Unsupported video format"}

    filename = str(uuid.uuid4()) + ".mp4"
    path = os.path.join("uploads", filename)

    with open(path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "message": "Video uploaded successfully",
        "video_id": filename
    }
