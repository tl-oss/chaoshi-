import os
import uuid
from datetime import datetime
from flask import request, current_app, send_from_directory
from werkzeug.utils import secure_filename
from PIL import Image
from app.utils import success_response, error_response, login_required
from app.api import upload_bp


def _allowed_file(filename, allowed_extensions):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions


def _get_upload_path(subfolder=''):
    upload_folder = current_app.config['UPLOAD_FOLDER']
    if subfolder:
        upload_folder = os.path.join(upload_folder, subfolder)
    os.makedirs(upload_folder, exist_ok=True)
    return upload_folder


def _compress_image(file_path, max_size=1024, quality=85):
    try:
        img = Image.open(file_path)
        w, h = img.size
        if max(w, h) > max_size:
            ratio = max_size / max(w, h)
            new_size = (int(w * ratio), int(h * ratio))
            img = img.resize(new_size, Image.LANCZOS)
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        img.save(file_path, 'JPEG', quality=quality, optimize=True)
        return True
    except Exception as e:
        return False


@upload_bp.route('/image', methods=['POST'])
@login_required
def upload_image():
    if 'file' not in request.files:
        return error_response('请选择图片文件')

    file = request.files['file']
    if file.filename == '':
        return error_response('请选择图片文件')

    if not _allowed_file(file.filename, current_app.config['ALLOWED_IMAGE_EXTENSIONS']):
        return error_response('不支持的图片格式')

    date_folder = datetime.now().strftime('%Y%m%d')
    upload_path = _get_upload_path(f'images/{date_folder}')

    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    file_path = os.path.join(upload_path, filename)
    file.save(file_path)

    _compress_image(file_path)

    relative_path = f'uploads/images/{date_folder}/{filename}'
    return success_response({
        'path': relative_path,
        'url': f'/{relative_path}',
        'filename': filename
    }, '上传成功')


@upload_bp.route('/excel', methods=['POST'])
@login_required
def upload_excel():
    if 'file' not in request.files:
        return error_response('请选择Excel文件')

    file = request.files['file']
    if file.filename == '':
        return error_response('请选择Excel文件')

    if not _allowed_file(file.filename, current_app.config['ALLOWED_EXCEL_EXTENSIONS']):
        return error_response('只支持Excel文件')

    upload_path = _get_upload_path('excel')
    filename = secure_filename(file.filename)
    name, ext = os.path.splitext(filename)
    new_filename = f"{name}_{uuid.uuid4().hex[:8]}{ext}"
    file_path = os.path.join(upload_path, new_filename)
    file.save(file_path)

    relative_path = f'uploads/excel/{new_filename}'
    return success_response({
        'path': relative_path,
        'url': f'/{relative_path}',
        'filename': filename,
        'file_path': file_path
    }, '上传成功')


@upload_bp.route('/<path:filename>', methods=['GET'])
def get_upload_file(filename):
    upload_folder = current_app.config['UPLOAD_FOLDER']
    return send_from_directory(upload_folder, filename)
