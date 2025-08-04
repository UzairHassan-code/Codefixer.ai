# D:\codefixer.ai\backend\app\main.py
from fastapi import FastAPI, UploadFile, File
from app.analyzer import analyze_code
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Enable CORS for your frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # frontend address
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    code = (await file.read()).decode("utf-8")
    results = analyze_code(code)
    return {"issues": results}
