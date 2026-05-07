import os
import re
import httpx
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, HttpUrl

from downloader import extract_info, get_direct_url, download_video, DownloadMode
from api_summarize import router as summarize_router

app = FastAPI(title="Video Downloader API")
app.include_router(summarize_router)

FRONTEND_DIR = Path(__file__).parent.parent / "frontend" / "dist"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ParseRequest(BaseModel):
    url: str


class DownloadRequest(BaseModel):
    url: str
    format_id: str
    mode: str = "video_audio"


class DirectUrlRequest(BaseModel):
    url: str
    format_id: str


@app.post("/api/parse")
async def parse_video(req: ParseRequest):
    try:
        data = extract_info(req.url)
        return {"success": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/direct-url")
async def direct_url(req: DirectUrlRequest):
    try:
        data = get_direct_url(req.url, req.format_id)
        return {"success": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/download")
async def download(req: DownloadRequest):
    try:
        mode = DownloadMode(req.mode)
        filepath, safe_title = download_video(req.url, req.format_id, mode)
        ext = Path(filepath).suffix
        media_type_map = {
            ".mp4": "video/mp4",
            ".webm": "video/webm",
            ".mkv": "video/x-matroska",
            ".flv": "video/x-flv",
            ".m4a": "audio/mp4",
            ".mp3": "audio/mpeg",
        }
        media_type = media_type_map.get(ext.lower(), "application/octet-stream")
        filename = f"{safe_title}{ext}"
        from urllib.parse import quote
        encoded = quote(filename, safe="")
        return FileResponse(
            filepath,
            media_type=media_type,
            filename=filename,
            headers={"Content-Disposition": f"attachment; filename*=UTF-8''{encoded}"},
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/thumbnail")
async def thumbnail(url: str = Query(...)):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
        }
        if "bilibili" in url.lower() or "hdslb" in url.lower():
            headers["Referer"] = "https://www.bilibili.com/"
            headers["Origin"] = "https://www.bilibili.com"
        elif "douyin" in url.lower():
            headers["Referer"] = "https://www.douyin.com/"
        elif "youtube" in url.lower() or "ytimg" in url.lower():
            headers["Referer"] = "https://www.youtube.com/"
        else:
            headers["Referer"] = url
        async with httpx.AsyncClient(timeout=15, follow_redirects=True, verify=False) as client:
            resp = await client.get(url, headers=headers)
            content_type = resp.headers.get("content-type", "image/jpeg")
            return StreamingResponse(
                resp.aiter_bytes(),
                media_type=content_type,
                headers={"Cache-Control": "public, max-age=86400"},
            )
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


if FRONTEND_DIR.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        file_path = FRONTEND_DIR / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        return HTMLResponse((FRONTEND_DIR / "index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
