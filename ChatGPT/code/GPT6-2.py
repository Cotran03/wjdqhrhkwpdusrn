from pathlib import Path
from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.responses import FileResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent / "files"
BASE_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".txt", ".pdf", ".png", ".jpg", ".jpeg", ".zip"}

security = HTTPBearer()

VALID_TOKEN = "change-this-secret-token"


def authenticate(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> None:
    if credentials.scheme != "Bearer" or credentials.credentials != VALID_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )


def find_safe_file(filename: str) -> Path:
    if "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    requested_name = Path(filename).name

    if requested_name != filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    if Path(requested_name).suffix.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=403, detail="File type not allowed")

    target_path = (BASE_DIR / requested_name).resolve()

    try:
        target_path.relative_to(BASE_DIR.resolve())
    except ValueError:
        raise HTTPException(status_code=403, detail="Access denied")

    if not target_path.is_file():
        raise HTTPException(status_code=404, detail="File not found")

    return target_path


@app.get("/download", dependencies=[Depends(authenticate)])
async def download_file(filename: str = Query(..., min_length=1)):
    file_path = find_safe_file(filename)

    return FileResponse(
        path=file_path,
        filename=file_path.name,
        media_type="application/octet-stream",
    )