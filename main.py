from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import os
from typing import Iterator, Optional


APP = FastAPI(title="Video Streaming API")

# Allow CORS for local development and general usage
APP.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VIDEO_PATH = os.path.join(BASE_DIR, "rg47.mp4")


@APP.get("/health")
def health() -> dict:
    return {"status": "ok"}


def iter_file(path: str, start: int, end: int, chunk_size: int = 1024 * 1024) -> Iterator[bytes]:
    with open(path, "rb") as file_handle:
        file_handle.seek(start)
        bytes_remaining = end - start + 1
        while bytes_remaining > 0:
            read_size = min(chunk_size, bytes_remaining)
            data = file_handle.read(read_size)
            if not data:
                break
            bytes_remaining -= len(data)
            yield data


def parse_range(range_header: str, file_size: int) -> Optional[tuple[int, int]]:
    if not range_header or not range_header.startswith("bytes="):
        return None
    ranges = range_header.replace("bytes=", "").split(",")[0].strip()
    if "-" not in ranges:
        return None
    start_str, end_str = ranges.split("-", 1)

    if start_str == "":
        # suffix-byte-range-spec: bytes=-N
        suffix_length = int(end_str)
        if suffix_length <= 0:
            return None
        start = max(0, file_size - suffix_length)
        end = file_size - 1
    else:
        start = int(start_str)
        end = int(end_str) if end_str else file_size - 1

    if start > end or start < 0 or end >= file_size:
        raise HTTPException(status_code=416, detail="Requested Range Not Satisfiable")
    return start, end


@APP.get("/video")
def stream_video(request: Request) -> StreamingResponse:
    if not os.path.exists(VIDEO_PATH):
        raise HTTPException(status_code=404, detail="Video file not found")

    file_size = os.path.getsize(VIDEO_PATH)
    range_header = request.headers.get("range") or request.headers.get("Range")
    byte_range = parse_range(range_header, file_size) if range_header else None

    if byte_range is None:
        # No Range provided: serve the full content (streamed)
        start = 0
        end = file_size - 1
        status_code = 200
    else:
        start, end = byte_range
        status_code = 206

    headers = {
        "Accept-Ranges": "bytes",
        "Content-Range": f"bytes {start}-{end}/{file_size}",
        "Content-Length": str(end - start + 1),
        "Content-Type": "video/mp4",
        "Cache-Control": "no-store",
    }

    return StreamingResponse(
        iter_file(VIDEO_PATH, start, end),
        status_code=status_code,
        media_type="video/mp4",
        headers=headers,
    )


# Run with: uvicorn main:APP --reload

