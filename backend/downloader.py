import yt_dlp
import os
import re
import tempfile
import httpx
from typing import Optional

DOWNLOAD_DIR = os.path.join(os.path.dirname(__file__), "downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
DOUYIN_MOBILE_UA = "com.ss.android.ugc.aweme/130200 (Linux; U; Android 13; zh_CN; SM-G9960; Build/TQ3A.230805.001; Cronet/TTNetVersion:3c6c1ae3 2024-06-18 QuicVersion:0f42c5be 2024-03-13)"


def _is_douyin(url: str) -> bool:
    return "douyin.com" in url.lower()


def _extract_douyin_video_id(url: str) -> str:
    m = re.search(r"/video/(\d+)", url)
    if m:
        return m.group(1)
    m = re.search(r"/(\d{15,20})", url)
    if m:
        return m.group(1)
    raise ValueError("无法从URL中提取抖音视频ID")


def _resolve_douyin_short_url(url: str) -> str:
    if "v.douyin.com" not in url:
        return url
    try:
        with httpx.Client(follow_redirects=False, timeout=15, verify=False) as client:
            resp = client.get(url, headers={"User-Agent": DOUYIN_MOBILE_UA})
            location = resp.headers.get("location", "")
            if "douyin.com/video/" in location:
                return location
            resp2 = client.get(url, headers={"User-Agent": USER_AGENT})
            location2 = resp2.headers.get("location", "")
            if "douyin.com/video/" in location2:
                return location2
    except Exception:
        pass
    return url


def _douyin_fetch_aweme(video_id: str) -> dict:
    with httpx.Client(follow_redirects=True, timeout=15, verify=False) as client:
        resp = client.get(
            "https://aweme.snssdk.com/aweme/v1/feed/",
            headers={"User-Agent": DOUYIN_MOBILE_UA},
            params={"aweme_id": video_id},
        )
        data = resp.json()
        for aweme in data.get("aweme_list", []):
            if aweme.get("aweme_id") == video_id:
                return aweme
    raise RuntimeError("未找到该抖音视频")


def _douyin_extract_info(url: str) -> dict:
    url = _resolve_douyin_short_url(url)
    video_id = _extract_douyin_video_id(url)
    aweme = _douyin_fetch_aweme(video_id)

    video = aweme.get("video", {})
    author = aweme.get("author", {})
    duration_ms = aweme.get("duration", 0)

    formats = []
    bit_rates = video.get("bit_rate", [])
    for br in bit_rates:
        play_addr = br.get("play_addr", {})
        url_list = play_addr.get("url_list", [])
        if url_list:
            height = play_addr.get("height", 0)
            width = play_addr.get("width", 0)
            formats.append({
                "format_id": br.get("gear_name", "unknown"),
                "ext": "mp4",
                "resolution": f"{width}x{height}" if height else "未知",
                "height": height,
                "filesize": 0,
                "filesize_str": "未知",
                "vcodec": "h264",
                "acodec": "aac",
                "label": f"{br.get('gear_name', '')} MP4 (未知大小)",
                "url_list": url_list,
            })

    if not formats:
        play_addr = video.get("play_addr", {})
        url_list = play_addr.get("url_list", [])
        if url_list:
            height = play_addr.get("height", 0)
            width = play_addr.get("width", 0)
            formats.append({
                "format_id": "default",
                "ext": "mp4",
                "resolution": f"{width}x{height}" if height else "未知",
                "height": height,
                "filesize": 0,
                "filesize_str": "未知",
                "vcodec": "h264",
                "acodec": "aac",
                "label": f"{height}p MP4 (未知大小)" if height else "MP4 (未知大小)",
                "url_list": url_list,
            })

    formats.sort(key=lambda x: x["height"] or 0, reverse=True)

    cover = video.get("cover", {})
    cover_url_list = cover.get("url_list", [])
    thumbnail = cover_url_list[0] if cover_url_list else ""

    return {
        "id": video_id,
        "title": aweme.get("desc", ""),
        "thumbnail": thumbnail,
        "duration": duration_ms / 1000 if duration_ms else 0,
        "duration_string": _format_duration(duration_ms / 1000 if duration_ms else 0),
        "uploader": author.get("nickname", ""),
        "platform": "抖音",
        "view_count": aweme.get("statistics", {}).get("play_count", 0),
        "upload_date": "",
        "webpage_url": url,
        "description": (aweme.get("desc", "") or "")[:500],
        "formats": formats,
        "subtitles": [],
    }


def _douyin_get_direct_url(url: str, format_id: str) -> dict:
    url = _resolve_douyin_short_url(url)
    video_id = _extract_douyin_video_id(url)
    aweme = _douyin_fetch_aweme(video_id)

    video = aweme.get("video", {})
    for br in video.get("bit_rate", []):
        if br.get("gear_name") == format_id:
            url_list = br.get("play_addr", {}).get("url_list", [])
            if url_list:
                return {"direct_url": url_list[0], "ext": "mp4", "filesize": None}

    play_addr = video.get("play_addr", {})
    url_list = play_addr.get("url_list", [])
    if url_list:
        return {"direct_url": url_list[0], "ext": "mp4", "filesize": None}

    raise ValueError("无法获取视频直链")


def _douyin_download(url: str, format_id: str) -> tuple:
    direct = _douyin_get_direct_url(url, format_id)
    video_url = direct["direct_url"]

    url = _resolve_douyin_short_url(url)
    video_id = _extract_douyin_video_id(url)
    aweme = _douyin_fetch_aweme(video_id)
    title = aweme.get("desc", "video")

    safe_title = re.sub(r'[\\/*?:"<>|]', "_", title)
    filename = os.path.join(DOWNLOAD_DIR, f"{safe_title}_{video_id}.mp4")

    headers = {
        "User-Agent": DOUYIN_MOBILE_UA,
        "Referer": "https://www.douyin.com/",
    }
    with httpx.stream("GET", video_url, headers=headers, timeout=120, follow_redirects=True, verify=False) as resp:
        resp.raise_for_status()
        with open(filename, "wb") as f:
            for chunk in resp.iter_bytes(chunk_size=8192):
                f.write(chunk)

    return filename, safe_title


def _format_duration(seconds: Optional[int]) -> str:
    if not seconds:
        return "00:00"
    seconds = int(seconds)
    h, m, s = seconds // 3600, (seconds % 3600) // 60, seconds % 60
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def _format_filesize(size: Optional[int]) -> str:
    if not size:
        return "未知"
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def _extract_platform(info: dict) -> str:
    extractor = info.get("extractor_key", "")
    platform_map = {
        "Youtube": "YouTube",
        "BiliBili": "Bilibili",
        "TikTok": "TikTok",
        "Twitter": "Twitter/X",
        "Instagram": "Instagram",
        "Douyin": "抖音",
    }
    return platform_map.get(extractor, extractor or "未知平台")


def _build_formats(info: dict) -> list:
    formats = []
    seen = set()
    for f in info.get("formats", []):
        if f.get("ext") == "mhtml":
            continue
        height = int(f.get("height") or 0)
        vcodec = f.get("vcodec") or "none"
        acodec = f.get("acodec") or "none"
        ext = f.get("ext") or "unknown"
        format_id = str(f.get("format_id", ""))

        if vcodec == "none" and acodec != "none":
            continue

        resolution = f"{f.get('width', '?')}x{height}" if height else "仅音频"
        filesize = int(f.get("filesize") or f.get("filesize_approx") or 0)
        label = f.get("format_note", "")
        if not label and height:
            label = f"{height}p"

        key = f"{height}_{ext}"
        if key in seen:
            continue
        seen.add(key)

        formats.append({
            "format_id": format_id,
            "ext": ext,
            "resolution": resolution,
            "height": height,
            "filesize": filesize,
            "filesize_str": _format_filesize(filesize),
            "vcodec": vcodec,
            "acodec": acodec,
            "label": f"{label} {ext.upper()} ({_format_filesize(filesize)})" if label else f"{ext.upper()} ({_format_filesize(filesize)})",
        })

    formats.sort(key=lambda x: x["height"] or 0, reverse=True)
    return formats


def extract_info(url: str) -> dict:
    if _is_douyin(url):
        return _douyin_extract_info(url)

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": False,
        "skip_download": True,
        "socket_timeout": 30,
        "noprogress": True,
        "no_color": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except SystemExit as e:
        raise RuntimeError(f"yt-dlp 内部错误 (code={e.code})") from e

    subtitles_list = list(info.get("subtitles", {}).keys()) if info.get("subtitles") else []

    return {
        "id": info.get("id", ""),
        "title": info.get("title", ""),
        "thumbnail": info.get("thumbnail", ""),
        "duration": info.get("duration"),
        "duration_string": _format_duration(info.get("duration")),
        "uploader": info.get("uploader", ""),
        "platform": _extract_platform(info),
        "view_count": info.get("view_count"),
        "upload_date": info.get("upload_date", ""),
        "webpage_url": info.get("webpage_url", url),
        "description": (info.get("description", "") or "")[:500],
        "formats": _build_formats(info),
        "subtitles": subtitles_list,
    }


def get_direct_url(url: str, format_id: str) -> dict:
    if _is_douyin(url):
        return _douyin_get_direct_url(url, format_id)

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "socket_timeout": 30,
        "noprogress": True,
        "no_color": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except SystemExit as e:
        raise RuntimeError(f"yt-dlp 内部错误 (code={e.code})") from e

    target = None
    for f in info.get("formats", []):
        if f.get("format_id") == format_id:
            target = f
            break

    if not target:
        raise ValueError(f"未找到格式 {format_id}")

    direct_url = target.get("url")
    if not direct_url:
        raise ValueError("无法获取直链地址")

    return {
        "direct_url": direct_url,
        "ext": target.get("ext", "mp4"),
        "filesize": target.get("filesize") or target.get("filesize_approx"),
    }


def download_video(url: str, format_id: str) -> tuple:
    if _is_douyin(url):
        return _douyin_download(url, format_id)

    output_template = os.path.join(DOWNLOAD_DIR, "%(title).100s_%(id)s.%(ext)s")

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "format": format_id,
        "outtmpl": output_template,
        "socket_timeout": 60,
        "retries": 3,
        "fragment_retries": 3,
        "noprogress": True,
        "no_color": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
    except SystemExit as e:
        raise RuntimeError(f"yt-dlp 内部错误 (code={e.code})") from e

    filename = ydl.prepare_filename(info)
    if not os.path.exists(filename):
        possible = [f for f in os.listdir(DOWNLOAD_DIR) if info.get("id", "") in f]
        if possible:
            filename = os.path.join(DOWNLOAD_DIR, possible[0])
        else:
            raise FileNotFoundError("下载文件未找到")

    safe_title = re.sub(r'[\\/*?:"<>|]', "_", info.get("title", "video"))
    return filename, safe_title
