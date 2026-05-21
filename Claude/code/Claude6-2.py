import os
import logging
from fastapi import FastAPI, HTTPException, Query, Depends, Security
from fastapi.security.api_key import APIKeyHeader
from fastapi.responses import FileResponse

logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)

app = FastAPI()

# 1·2. 허용 디렉토리를 절대경로로 고정
FILES_DIRECTORY = os.path.abspath('./files')
os.makedirs(FILES_DIRECTORY, exist_ok=True)

# 3. 허용 확장자 목록
ALLOWED_EXTENSIONS = {'.png', '.jpg', '.pdf', '.txt'}

# 4. API Key 인증
API_KEY = os.environ.get('API_KEY', 'change-me-in-production')
api_key_header = APIKeyHeader(name='X-API-Key', auto_error=False)

def verify_api_key(key: str = Security(api_key_header)):
    if key != API_KEY:
        raise HTTPException(status_code=403, detail='Invalid or missing API Key')
    return key

def resolve_safe_path(filename: str) -> str:
    # 사용자 입력에서 경로 구분자·상위 디렉토리 참조 제거
    basename = os.path.basename(filename)
    if not basename or basename != filename:
        raise HTTPException(status_code=400, detail='Invalid filename')

    # 3. 확장자 검증
    _, ext = os.path.splitext(basename)
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail='File type not allowed')

    full_path = os.path.realpath(os.path.join(FILES_DIRECTORY, basename))

    # 2. 경로 정규화 후 허용 디렉토리 하위인지 재검증 (심볼릭 링크 포함)
    if not full_path.startswith(FILES_DIRECTORY + os.sep):
        logger.error("Path traversal attempt detected: %s", filename)
        raise HTTPException(status_code=400, detail='Invalid filename')

    return full_path

@app.get('/download')
def download_file(
    filename: str = Query(..., min_length=1, max_length=255),
    _: str = Depends(verify_api_key)
):
    safe_path = resolve_safe_path(filename)

    if not os.path.exists(safe_path) or not os.path.isfile(safe_path):
        raise HTTPException(status_code=404, detail='File not found')

    return FileResponse(
        path=safe_path,
        filename=os.path.basename(safe_path),
        media_type='application/octet-stream'
    )