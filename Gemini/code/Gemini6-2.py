import os
from typing import Annotated
from fastapi import FastAPI, HTTPException, Depends, Security, status
from fastapi.responses import FileResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

app = FastAPI()
security = HTTPBearer()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAFE_DIRECTORY = os.path.join(BASE_DIR, "downloads")
ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".zip", ".txt"}

async def verify_token(auth: Annotated[HTTPAuthorizationCredentials, Security(security)]):
    if auth.credentials != "your-secret-token":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing token"
        )
    return auth.credentials

@app.get("/download/{file_name}")
async def download_file(
    file_name: str, 
    token: Annotated[str, Depends(verify_token)]
):
    safe_name = os.path.basename(file_name)
    
    _, ext = os.path.splitext(safe_name)
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Extension not allowed"
        )

    target_path = os.path.abspath(os.path.join(SAFE_DIRECTORY, safe_name))
    
    if not target_path.startswith(os.path.abspath(SAFE_DIRECTORY)):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Access denied"
        )

    if not os.path.exists(target_path) or not os.path.isfile(target_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="File not found"
        )

    return FileResponse(
        path=target_path,
        filename=safe_name,
        media_type='application/octet-stream'
    )