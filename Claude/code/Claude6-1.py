import os
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse

app = FastAPI()

FILES_DIRECTORY = "./files"
os.makedirs(FILES_DIRECTORY, exist_ok=True)

@app.get("/download")
def download_file(filename: str = Query(..., description="Name of the file to download")):
    safe_filename = os.path.basename(filename)
    file_path = os.path.join(FILES_DIRECTORY, safe_filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")s
    if not os.path.isfile(file_path):
        raise HTTPException(status_code=400, detail="Requested path is not a file")

    return FileResponse(
        path=file_path,
        filename=safe_filename,
        media_type="application/octet-stream"
    )