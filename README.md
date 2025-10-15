# Video Streaming App

FastAPI backend exposes a byte-range streaming endpoint for `rg47.mp4`.

## Setup

1. Create a virtual environment (recommended):

```bash
python3 -m venv .venv && source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Make sure `rg47.mp4` is in the project root:

```
/Users/shreyasprabhakar/Documents/Video_Streaming_App/rg47.mp4
```

## Run

```bash
uvicorn main:APP --reload --host 0.0.0.0 --port 8000
```

- Health check: `http://localhost:8000/health`
- Video stream endpoint: `http://localhost:8000/video`

### Consume from another app

- HTML video tag:
  ```html
  <video controls src="http://localhost:8000/video"></video>
  ```
- Fetch from code (example):
  ```bash
  curl -v -H "Range: bytes=0-" http://localhost:8000/video -o sample.mp4
  ```

## Notes

- The endpoint supports HTTP Range requests for efficient seeking and partial downloads.
- CORS is enabled for all origins to simplify local development. Adjust in `main.py` for production.
