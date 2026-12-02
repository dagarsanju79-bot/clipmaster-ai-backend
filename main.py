
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from scenedetect import open_video, SceneManager
from scenedetect.detectors import ContentDetector
import os
import uuid
import shutil

app = FastAPI(title="Clipmaster AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED = (".mp4", ".mov", ".mkv", ".webm")

@app.get("/")
def home():
    return {
        "message": "Clipmaster AI Backend is running!",
        "status": "online"
    }

@app.post("/upload")
async def upload_video(file: UploadFile = File(...)):
    original_name = file.filename or ""

    extension = os.path.splitext(original_name)[1].lower()

    if extension not in ALLOWED:
        raise HTTPException(
            status_code=400,
            detail="Unsupported video format"
        )

    video_id = str(uuid.uuid4()) + extension
    path = os.path.join(UPLOAD_DIR, video_id)

    with open(path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "message": "Video uploaded successfully",
        "video_id": video_id
    }

@app.get("/analyze/{video_id}")
def analyze_video(video_id: str):

    if os.path.basename(video_id) != video_id:
        raise HTTPException(status_code=400, detail="Invalid video ID")

    path = os.path.join(UPLOAD_DIR, video_id)

    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="Video not found")

    try:
        video = open_video(path)
        manager = SceneManager()

        manager.add_detector(
            ContentDetector(threshold=27.0)
        )

        manager.detect_scenes(video)
        scenes = manager.get_scene_list()

        results = []

        for index, scene in enumerate(scenes):
            start = scene[0].get_seconds()
            end = scene[1].get_seconds()
            duration = end - start

            results.append({
                "scene": index + 1,
                "start": round(start, 2),
                "end": round(end, 2),
                "duration": round(duration, 2)
            })

        return {
            "message": "Scene analysis completed",
            "video_id": video_id,
            "total_scenes": len(results),
            "candidates": results,
            "viral_ai": "Not enabled yet"
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
@app.get("/viral-moments/{video_id}")
def viral_moments(video_id: str):

    if os.path.basename(video_id) != video_id:
        raise HTTPException(status_code=400, detail="Invalid video ID")

    path = os.path.join(UPLOAD_DIR, video_id)

    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="Video not found")

    try:
        video = open_video(path)
        manager = SceneManager()

        manager.add_detector(
            ContentDetector(threshold=27.0)
        )

        manager.detect_scenes(video=video)
        scenes = manager.get_scene_list()

        candidates = []

        for i in range(len(scenes)):
            start = scenes[i][0].get_seconds()

            for j in range(i, len(scenes)):
                end = scenes[j][1].get_seconds()
                duration = end - start

                if duration > 60:
                    break

                if duration >= 15:
                    scene_count = j - i + 1

                    duration_bonus = (
                        1 - abs(duration - 30) / 30
                    )

                    score = min(
                        100,
                        round(
                            (scene_count / duration) * 300
                            + duration_bonus * 20,
                            1
                        )
                    )

                    candidates.append({
                        "start": round(start, 2),
                        "end": round(end, 2),
                        "duration": round(duration, 2),
                        "viral_score": score,
                        "scene_count": scene_count
                    })

        candidates.sort(
            key=lambda x: x["viral_score"],
            reverse=True
        )

        selected = []

        for candidate in candidates:
            overlap = any(
                candidate["start"] < item["end"]
                and candidate["end"] > item["start"]
                for item in selected
            )

            if not overlap:
                selected.append(candidate)

            if len(selected) >= 5:
                break

        return {
            "message": "Viral moments detected!",
            "video_id": video_id,
            "total_moments": len(selected),
            "viral_moments": selected,
            "method": "Scene-change heuristic"
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
