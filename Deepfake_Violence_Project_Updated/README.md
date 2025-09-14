# Deepfake / Violence Detection - Flask Prototype (Updated)


## Overview
This prototype implements a lightweight Flask application that:
- Accepts video/image uploads and analyzes them for a heuristic 'violence score'.
- Supports **real-time webcam snapshots** (client captures frames and sends them to server for analysis).
- Extracts faces (suspect/victim images) from sampled frames and from realtime snapshots.
- Classifies simple violence level: Low / Moderate / High (heuristic).

## What changed in this update
- Added `/realtime` page for webcam capture and live snapshot analysis.
- Added `violence_level` field (Low/Moderate/High) derived from score.
- Improved README and demo script.

## How to run (local)
1. Create a Python environment (Python 3.8+ recommended)
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   python app.py
   ```
4. Open `http://127.0.0.1:8080` in your browser
5. For realtime webcam test, go to `http://127.0.0.1:8080/realtime`

## Realtime usage
- The Realtime page will ask for webcam permission. It sends periodic snapshots to the server and displays the returned label, score, and face thumbnails.

## How to deploy (Heroku)
- Commit this repo to GitHub.
- Create a Heroku app and connect GitHub repo OR push via Heroku CLI.
- Ensure `Procfile` exists (provided) and `requirements.txt` contains dependencies.

## Demo script (60-90s)
1. Open the app in browser (index).
2. Upload a short sample video (3–10s) or use the Realtime page and press Start.
3. Show the result page and point to the label, violence score, and extracted faces.
4. Explain limitations and how a production model would replace heuristics.

## Notes and limitations
- This is a heuristic prototype using frame-differences and image sharpness approximations. For robust violence/deepfake detection, integrate a pretrained model (action recognition or specialized classifiers).

## Files
- `app.py` : Flask application with `/` (upload) and `/realtime` (webcam) endpoints
- `model.py` : Heuristic detection + face extraction
- `templates/` : HTML templates including realtime.html
- `static/js/realtime.js` : client JS to capture webcam snapshots
- `static/outputs` : Saved face images and outputs
