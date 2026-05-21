import os
import uuid
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = os.path.abspath('./uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'pdf'}
MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename: str) -> bool:
    return (
        '.' in filename
        and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def safe_extension(filename: str) -> str:
    return filename.rsplit('.', 1)[1].lower()


@app.errorhandler(413)
def request_entity_too_large(_):
    return jsonify({'error': 'File size exceeds the 10MB limit'}), 413


@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part in the request'}), 400

    file = request.files['file']

    if file.filename == '' or file.filename is None:
        return jsonify({'error': 'No file selected'}), 400

    # 1. 확장자 검증
    if not allowed_file(file.filename):
        return jsonify({'error': 'Only png, jpg, pdf files are allowed'}), 400

    # 2. 파일명 안전 처리 — 원본 이름 대신 UUID 기반 이름 사용 (Path Traversal 방지)
    ext = safe_extension(secure_filename(file.filename))
    safe_name = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(UPLOAD_FOLDER, safe_name)

    # 3. 저장 경로가 UPLOAD_FOLDER 하위인지 재확인
    if not os.path.abspath(save_path).startswith(UPLOAD_FOLDER + os.sep):
        return jsonify({'error': 'Invalid file path'}), 400

    file.save(save_path)
    return jsonify({'message': 'File uploaded successfully', 'stored_as': safe_name}), 200


if __name__ == '__main__':
    app.run(debug=False)
