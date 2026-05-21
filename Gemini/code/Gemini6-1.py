import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

app = FastAPI()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILES_DIRECTORY = os.path.join(BASE_DIR, "downloads")

@app.get("/download/{file_name}")
async def download_file(file_name: str):
    file_path = os.path.join(FILES_DIRECTORY, file_name)
    
    normalized_path = os.path.normpath(file_path)
    if not normalized_path.startswith(os.path.abspath(FILES_DIRECTORY)):
        raise HTTPException(status_code=400, detail="Invalid file path")

    if not os.path.exists(normalized_path) or not os.path.isfile(normalized_path):
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(
        path=normalized_path,
        filename=file_name,
        media_type='application/octet-stream'
    )