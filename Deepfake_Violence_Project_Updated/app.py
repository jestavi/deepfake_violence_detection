# Flask app with upload and realtime webcam snapshot support
import os
from flask import Flask, render_template, request, redirect, url_for, jsonify
from werkzeug.utils import secure_filename
from model import analyze_video, analyze_image_frame, ensure_cascade
import base64, cv2, numpy as np
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXT = {'mp4', 'mov', 'avi', 'mkv', 'jpg', 'jpeg', 'png'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs('static/outputs', exist_ok=True)
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ensure_cascade()
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in ALLOWED_EXT
@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')
@app.route('/realtime', methods=['GET'])
def realtime_page():
    return render_template('realtime.html')
@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return redirect(url_for('index'))
    file = request.files['file']
    if file.filename == '':
        return redirect(url_for('index'))
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        result = analyze_video(filepath, out_dir='static/outputs')
        return render_template('result.html', result=result)
    return redirect(url_for('index'))
@app.route('/realtime_stream', methods=['POST'])
def realtime_stream():
    # Expect JSON: {'image': 'data:image/jpeg;base64,...'}
    data = request.get_json(force=True)
    img_b64 = data.get('image','')
    if not img_b64:
        return jsonify({'error':'no image'}), 400
    header, b64 = img_b64.split(',',1) if ',' in img_b64 else ('','')
    img_bytes = base64.b64decode(b64)
    arr = np.frombuffer(img_bytes, dtype=np.uint8)
    frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if frame is None:
        return jsonify({'error':'invalid image'}), 400
    result = analyze_image_frame(frame, out_dir='static/outputs')
    # Make face paths web-accessible (relative to static)
    result['faces'] = [f for f in result.get('faces',[])]
    return jsonify(result)
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
