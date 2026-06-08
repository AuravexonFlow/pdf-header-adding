from flask import Flask, render_template, request, send_file, jsonify, session
from PIL import Image
import fitz
import os
import io
import uuid
import zipfile
import shutil

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max upload
app.config['UPLOAD_FOLDER'] = 'temp_uploads'
app.config['OUTPUT_FOLDER'] = 'temp_outputs'

HEADER_IMAGE = '1.png'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload():
    if 'pdf_files' not in request.files:
        return jsonify({'error': 'No files uploaded'}), 400

    files = request.files.getlist('pdf_files')
    if not files or files[0].filename == '':
        return jsonify({'error': 'No files selected'}), 400

    batch_id = str(uuid.uuid4())
    batch_upload_dir = os.path.join(app.config['UPLOAD_FOLDER'], batch_id)
    batch_output_dir = os.path.join(app.config['OUTPUT_FOLDER'], batch_id)
    os.makedirs(batch_upload_dir, exist_ok=True)
    os.makedirs(batch_output_dir, exist_ok=True)

    session['batch_id'] = batch_id

    processed = 0
    errors = 0

    for file in files:
        if not file.filename.lower().endswith('.pdf'):
            continue

        try:
            input_path = os.path.join(batch_upload_dir, file.filename)
            file.save(input_path)

            name_without_ext = os.path.splitext(file.filename)[0]
            output_filename = f"{name_without_ext}_header.pdf"
            output_path = os.path.join(batch_output_dir, output_filename)

            add_header_to_pdf(input_path, output_path)
            processed += 1

        except Exception as e:
            errors += 1
            print(f"Error processing {file.filename}: {str(e)}")

    if processed == 0:
        shutil.rmtree(batch_upload_dir, ignore_errors=True)
        shutil.rmtree(batch_output_dir, ignore_errors=True)
        return jsonify({'error': 'No valid PDFs processed'}), 400

    output_files = os.listdir(batch_output_dir)

    return jsonify({
        'success': True,
        'processed': processed,
        'errors': errors,
        'files': output_files,
        'batch_id': batch_id
    })


@app.route('/download/<batch_id>/<filename>')
def download_file(batch_id, filename):
    output_dir = os.path.join(app.config['OUTPUT_FOLDER'], batch_id)
    file_path = os.path.join(output_dir, filename)

    if not os.path.exists(file_path):
        return "File not found", 404

    return send_file(
        file_path,
        as_attachment=True,
        download_name=filename,
        mimetype='application/pdf'
    )


@app.route('/download-all/<batch_id>')
def download_all(batch_id):
    output_dir = os.path.join(app.config['OUTPUT_FOLDER'], batch_id)

    if not os.path.exists(output_dir):
        return "Files not found", 404

    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for filename in os.listdir(output_dir):
            file_path = os.path.join(output_dir, filename)
            zipf.write(file_path, filename)

    zip_buffer.seek(0)
    return send_file(
        zip_buffer,
        as_attachment=True,
        download_name='header_pdfs.zip',
        mimetype='application/zip'
    )


def add_header_to_pdf(input_path, output_path):
    doc = fitz.open(input_path)

    if len(doc) == 0:
        raise ValueError("PDF is empty")

    page = doc[0]

    header_img_path = os.path.join(os.path.dirname(__file__), HEADER_IMAGE)
    header_img = Image.open(header_img_path)
    img_width, img_height = header_img.size

    # Scale image to fit A4 page width (pixels -> PDF points)
    # Image is 1587x2245px @ 96DPI; A4 is 595x842 points
    page_width = page.rect.width
    scale = page_width / img_width
    target_width = page_width
    target_height = img_height * scale

    img_rect = fitz.Rect(0, 0, target_width, target_height)
    page.insert_image(img_rect, filename=header_img_path)

    doc.save(output_path)
    doc.close()


if __name__ == '__main__':
    print("\n" + "=" * 50)
    print("  PDF Header Adder - Web App")
    print("  Open: http://127.0.0.1:5000")
    print("=" * 50 + "\n")
    app.secret_key = os.urandom(24)
    app.run(debug=True)
