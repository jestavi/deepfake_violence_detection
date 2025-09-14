# Enhanced model utilities: frame-based analysis + single-frame analysis for realtime snapshots.
import cv2, os, numpy as np
HAAR_URL = 'haarcascade_frontalface_default.xml'
def ensure_cascade():
    cascade_path = os.path.join(os.getcwd(), HAAR_URL)
    if not os.path.exists(cascade_path):
        try:
            cascade_src = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            with open(cascade_path, 'wb') as w, open(cascade_src, 'rb') as r:
                w.write(r.read())
        except Exception as e:
            print('Could not copy cascade from cv2.data:', e)
def extract_frames(video_path, every_n_frames=10, max_frames=200):
    cap = cv2.VideoCapture(video_path)
    frames = []
    idx = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        if idx % every_n_frames == 0:
            frames.append(frame)
        idx += 1
        if len(frames) >= max_frames:
            break
    cap.release()
    return frames
def violence_score_from_frames(frames):
    if not frames or len(frames) < 2:
        return 0.0
    diffs = []
    for i in range(1, len(frames)):
        a = cv2.cvtColor(frames[i-1], cv2.COLOR_BGR2GRAY)
        b = cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY)
        diff = cv2.absdiff(a,b)
        diffs.append(np.mean(diff))
    avg = float(np.mean(diffs))
    # Normalize to 0-1 range
    score = (avg - 6.0) / 30.0
    score = max(0.0, min(1.0, score))
    return score
def classify_violence_level(score):
    # Simple mapping to types/categories
    if score < 0.20:
        return 'Low'
    elif score < 0.45:
        return 'Moderate'
    else:
        return 'High'
def extract_faces_from_frame(frame, out_dir, prefix='face'):
    os.makedirs(out_dir, exist_ok=True)
    cascade = cv2.CascadeClassifier(os.path.join(os.getcwd(), HAAR_URL))
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(30,30))
    saved = []
    for i, (x,y,w,h) in enumerate(faces):
        face_img = frame[y:y+h, x:x+w]
        fname = os.path.join(out_dir, f"{prefix}_{i}.jpg")
        cv2.imwrite(fname, face_img)
        saved.append(os.path.relpath(fname, start='static'))
    return saved
def analyze_video(path, out_dir='static/outputs'):
    os.makedirs(out_dir, exist_ok=True)
    ext = path.rsplit('.',1)[-1].lower()
    if ext in ['jpg','jpeg','png']:
        frames = [cv2.imread(path)]
    else:
        frames = extract_frames(path, every_n_frames=8, max_frames=120)
    score = violence_score_from_frames(frames)
    level = classify_violence_level(score)
    label = 'Violence Suspected' if score >= 0.35 else 'No Major Violence Detected'
    faces_saved = []
    for idx, f in enumerate(frames[:6]):
        saved = extract_faces_from_frame(f, out_dir, prefix=f'frame{idx}')
        faces_saved.extend(saved)
    faces_saved = faces_saved[:8]
    return {
        'filename': os.path.basename(path),
        'frames_analyzed': len(frames),
        'violence_score': round(score,3),
        'violence_level': level,
        'label': label,
        'faces': faces_saved
    }
def analyze_image_frame(frame, out_dir='static/outputs'):
    # Analyze a single frame (used by realtime snapshots)
    os.makedirs(out_dir, exist_ok=True)
    # For single frame, we cannot compute motion score — approximate by Laplacian variance (sharpness/motion hint)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    lap = cv2.Laplacian(gray, cv2.CV_64F)
    var = float(lap.var())
    # Map variance to 0-1 score roughly (heuristic)
    score = (var - 20.0) / 200.0
    score = max(0.0, min(1.0, score))
    level = classify_violence_level(score)
    label = 'Violence Suspected' if score >= 0.35 else 'No Major Violence Detected'
    faces = extract_faces_from_frame(frame, out_dir, prefix='rt')
    return {
        'frames_analyzed': 1,
        'violence_score': round(score,3),
        'violence_level': level,
        'label': label,
        'faces': faces
    }
