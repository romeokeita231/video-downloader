import yt_dlp
import os
import re
import time
import hashlib
import tempfile
import subprocess
import httpx
from enum import Enum
from typing import Optional
from functools import reduce
from urllib.parse import urlencode

DOWNLOAD_DIR = os.path.join(os.path.dirname(__file__), "downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
DOUYIN_MOBILE_UA = "com.ss.android.ugc.aweme/130200 (Linux; U; Android 13; zh_CN; SM-G9960; Build/TQ3A.230805.001; Cronet/TTNetVersion:3c6c1ae3 2024-06-18 QuicVersion:0f42c5be 2024-03-13)"


class DownloadMode(str, Enum):
    VIDEO_AUDIO = "video_audio"
    VIDEO_ONLY = "video_only"
    AUDIO_ONLY = "audio_only"

MIXIN_KEY_ENC_TAB = [46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35, 27, 43, 5, 49, 33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13, 37, 48, 7, 16, 24, 55, 40, 61, 26, 17, 0, 1, 60, 51, 30, 4, 22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11, 36, 20, 52, 44, 34]

BILIBILI_HEADERS = {
    "User-Agent": USER_AGENT,
    "Referer": "https://www.bilibili.com/",
    "Origin": "https://www.bilibili.com",
}

BILIBILI_QUALITY_MAP = {
    127: ("8K", 4320),
    126: ("杜比视界", 2160),
    125: ("HDR", 2160),
    120: ("4K", 2160),
    116: ("1080P60", 1080),
    112: ("1080P+", 1080),
    80:  ("1080P", 1080),
    74:  ("720P60", 720),
    64:  ("720P", 720),
    32:  ("480P", 480),
    16:  ("360P", 360),
    6:   ("240P", 240),
}

_wbi_keys_cache = None
_wbi_keys_time = 0


def _get_mixin_key(orig: str) -> str:
    return reduce(lambda s, i: s + orig[i], MIXIN_KEY_ENC_TAB, '')[:32]


def _enc_wbi(params: dict, img_key: str, sub_key: str) -> dict:
    mixin_key = _get_mixin_key(img_key + sub_key)
    curr_time = round(time.time())
    params['wts'] = curr_time
    params = dict(sorted(params.items()))
    params = {k: ''.join(filter(lambda c: c not in "!'()*", str(v))) for k, v in params.items()}
    query = urlencode(params)
    wbi_sign = hashlib.md5((query + mixin_key).encode()).hexdigest()
    params['w_rid'] = wbi_sign
    return params


def _get_wbi_keys() -> tuple:
    global _wbi_keys_cache, _wbi_keys_time
    if _wbi_keys_cache and time.time() - _wbi_keys_time < 3600:
        return _wbi_keys_cache
    with httpx.Client(timeout=15, verify=False) as client:
        resp = client.get('https://api.bilibili.com/x/web-interface/nav', headers=BILIBILI_HEADERS)
        data = resp.json()
        wbi_img = data['data']['wbi_img']
        img_key = wbi_img['img_url'].rsplit('/', 1)[1].split('.')[0]
        sub_key = wbi_img['sub_url'].rsplit('/', 1)[1].split('.')[0]
        _wbi_keys_cache = (img_key, sub_key)
        _wbi_keys_time = time.time()
        return _wbi_keys_cache


def _is_bilibili(url: str) -> bool:
    return "bilibili.com" in url.lower() or "b23.tv" in url.lower()


def _extract_bvid(url: str) -> str:
    m = re.search(r'BV[a-zA-Z0-9]{10}', url)
    if m:
        return m.group(0)
    m = re.search(r'av(\d+)', url, re.IGNORECASE)
    if m:
        return m.group(0)
    raise ValueError("无法从URL中提取B站视频ID")


def _bilibili_get_video_info(bvid: str) -> dict:
    params = {"bvid": bvid} if bvid.upper().startswith("BV") else {"aid": bvid[2:]}
    with httpx.Client(timeout=15, verify=False) as client:
        resp = client.get("https://api.bilibili.com/x/web-interface/view", params=params, headers=BILIBILI_HEADERS)
        data = resp.json()
        if data["code"] != 0:
            raise RuntimeError(f"B站API错误: {data['message']}")
        return data["data"]


def _bilibili_get_playurl(bvid: str, cid: int) -> dict:
    params = {
        "bvid": bvid,
        "cid": cid,
        "qn": 80,
        "fnval": 4048,
        "fnver": 0,
        "fourk": 1,
        "try_look": 1,
    }
    with httpx.Client(timeout=15, verify=False) as client:
        resp = client.get("https://api.bilibili.com/x/player/playurl", params=params, headers=BILIBILI_HEADERS)
        data = resp.json()
        if data["code"] != 0:
            raise RuntimeError(f"B站取流API错误: {data['message']}")
        return data["data"]


def _bilibili_build_formats(playurl_data: dict) -> list:
    formats = []
    dash = playurl_data.get("dash")
    if not dash:
        return formats

    video_streams = dash.get("video", [])
    audio_streams = dash.get("audio", [])

    seen = set()
    for v in video_streams:
        codec_name = v.get("codecs", "")
        if "avc" in codec_name.lower():
            vcodec = "avc1"
        elif "hev" in codec_name.lower():
            vcodec = "hevc"
        elif "av1" in codec_name.lower():
            vcodec = "av1"
        else:
            vcodec = codec_name

        qid = v["id"]
        if qid in seen:
            continue
        seen.add(qid)

        qname, qheight = BILIBILI_QUALITY_MAP.get(qid, (f"{v.get('height', 0)}P", v.get("height", 0)))
        fps = v.get("fps", 0)

        label_parts = [qname]
        if fps and fps > 30:
            label_parts.append(f"{fps}帧")

        format_id = f"video_{qid}"
        formats.append({
            "format_id": format_id,
            "ext": "mp4",
            "resolution": f"{v.get('width', 0)}x{qheight}",
            "height": qheight,
            "filesize": 0,
            "vcodec": vcodec,
            "acodec": "none",
            "label": f"{' '.join(label_parts)}",
            "_video_url": v.get("baseUrl") or v.get("base_url", ""),
            "_audio_urls": [a.get("baseUrl") or a.get("base_url", "") for a in audio_streams],
        })

    formats.sort(key=lambda x: x["height"] or 0, reverse=True)
    return formats


def _bilibili_extract_info(url: str) -> dict:
    bvid = _extract_bvid(url)
    info = _bilibili_get_video_info(bvid)
    cid = info.get("cid", 0)

    playurl_data = _bilibili_get_playurl(bvid, cid)

    duration = info.get("duration", 0)
    upload_date = time.strftime("%Y%m%d", time.localtime(info.get("pubdate", 0))) if info.get("pubdate") else ""

    return {
        "id": bvid,
        "title": info.get("title", ""),
        "thumbnail": info.get("pic", ""),
        "duration": duration,
        "duration_string": _format_duration(duration),
        "uploader": info.get("owner", {}).get("name", ""),
        "platform": "Bilibili",
        "view_count": info.get("stat", {}).get("view", 0),
        "upload_date": upload_date,
        "webpage_url": url,
        "description": (info.get("desc", "") or "")[:500],
        "formats": _bilibili_build_formats(playurl_data),
        "subtitles": [],
        "modes": [
            {"value": "video_audio", "label": "视频+音频"},
            {"value": "video_only", "label": "仅视频"},
            {"value": "audio_only", "label": "仅音频"},
        ],
    }


def _bilibili_download_video_audio(url: str, format_id: str) -> tuple:
    bvid = _extract_bvid(url)
    info = _bilibili_get_video_info(bvid)
    cid = info.get("cid", 0)
    title = info.get("title", "video")

    playurl_data = _bilibili_get_playurl(bvid, cid)
    dash = playurl_data.get("dash")
    if not dash:
        raise RuntimeError("无法获取DASH流")

    video_stream = None
    for v in dash.get("video", []):
        if f"video_{v['id']}" == format_id:
            video_stream = v
            break

    if not video_stream:
        raise ValueError(f"未找到格式 {format_id}")

    video_url = video_stream.get("baseUrl") or video_stream.get("base_url", "")
    audio_streams = dash.get("audio", [])
    audio_url = audio_streams[0].get("baseUrl") or audio_streams[0].get("base_url", "") if audio_streams else ""

    safe_title = re.sub(r'[\\/*?:"<>|]', "_", title)
    video_tmp = os.path.join(DOWNLOAD_DIR, f"_v_{bvid}.m4s")
    audio_tmp = os.path.join(DOWNLOAD_DIR, f"_a_{bvid}.m4s")
    output = os.path.join(DOWNLOAD_DIR, f"{safe_title}_{bvid}.mp4")

    dl_headers = {**BILIBILI_HEADERS, "Range": "bytes=0-"}

    with httpx.stream("GET", video_url, headers=dl_headers, timeout=120, follow_redirects=True, verify=False) as resp:
        resp.raise_for_status()
        with open(video_tmp, "wb") as f:
            for chunk in resp.iter_bytes(8192):
                f.write(chunk)

    if audio_url:
        with httpx.stream("GET", audio_url, headers=dl_headers, timeout=120, follow_redirects=True, verify=False) as resp:
            resp.raise_for_status()
            with open(audio_tmp, "wb") as f:
                for chunk in resp.iter_bytes(8192):
                    f.write(chunk)

    if audio_url:
        subprocess.run([
            "ffmpeg", "-y", "-i", video_tmp, "-i", audio_tmp,
            "-c:v", "copy", "-c:a", "copy", output
        ], check=True, capture_output=True)
        os.remove(video_tmp)
        os.remove(audio_tmp)
    else:
        os.rename(video_tmp, output)

    return output, safe_title


def _bilibili_download_video_only(url: str, format_id: str) -> tuple:
    bvid = _extract_bvid(url)
    info = _bilibili_get_video_info(bvid)
    cid = info.get("cid", 0)
    title = info.get("title", "video")

    playurl_data = _bilibili_get_playurl(bvid, cid)
    dash = playurl_data.get("dash")
    if not dash:
        raise RuntimeError("无法获取DASH流")

    video_stream = None
    for v in dash.get("video", []):
        if f"video_{v['id']}" == format_id:
            video_stream = v
            break

    if not video_stream:
        raise ValueError(f"未找到格式 {format_id}")

    video_url = video_stream.get("baseUrl") or video_stream.get("base_url", "")

    safe_title = re.sub(r'[\\/*?:"<>|]', "_", title)
    video_tmp = os.path.join(DOWNLOAD_DIR, f"_v_{bvid}.m4s")
    output = os.path.join(DOWNLOAD_DIR, f"{safe_title}_{bvid}_video.mp4")

    dl_headers = {**BILIBILI_HEADERS, "Range": "bytes=0-"}

    with httpx.stream("GET", video_url, headers=dl_headers, timeout=120, follow_redirects=True, verify=False) as resp:
        resp.raise_for_status()
        with open(video_tmp, "wb") as f:
            for chunk in resp.iter_bytes(8192):
                f.write(chunk)

    subprocess.run([
        "ffmpeg", "-y", "-i", video_tmp, "-c:v", "copy", "-an", output
    ], check=True, capture_output=True)
    os.remove(video_tmp)

    return output, safe_title


def _bilibili_download_audio_only(url: str, format_id: str) -> tuple:
    bvid = _extract_bvid(url)
    info = _bilibili_get_video_info(bvid)
    cid = info.get("cid", 0)
    title = info.get("title", "video")

    playurl_data = _bilibili_get_playurl(bvid, cid)
    dash = playurl_data.get("dash")
    if not dash:
        raise RuntimeError("无法获取DASH流")

    audio_streams = dash.get("audio", [])
    if not audio_streams:
        raise RuntimeError("无可用音频流")

    audio_url = audio_streams[0].get("baseUrl") or audio_streams[0].get("base_url", "")

    safe_title = re.sub(r'[\\/*?:"<>|]', "_", title)
    audio_tmp = os.path.join(DOWNLOAD_DIR, f"_a_{bvid}.m4s")
    output = os.path.join(DOWNLOAD_DIR, f"{safe_title}_{bvid}_audio.m4a")

    dl_headers = {**BILIBILI_HEADERS, "Range": "bytes=0-"}

    with httpx.stream("GET", audio_url, headers=dl_headers, timeout=120, follow_redirects=True, verify=False) as resp:
        resp.raise_for_status()
        with open(audio_tmp, "wb") as f:
            for chunk in resp.iter_bytes(8192):
                f.write(chunk)

    subprocess.run([
        "ffmpeg", "-y", "-i", audio_tmp, "-c:a", "copy", "-vn", output
    ], check=True, capture_output=True)
    os.remove(audio_tmp)

    return output, safe_title


def _is_douyin(url: str) -> bool:
    return "douyin.com" in url.lower()


def _normalize_url(url: str) -> str:
    import re as _re
    url = url.strip()
    if not _re.match(r'^https?://', url):
        url = 'https://' + url
    url = _re.sub(r'^(https?://)bilibili\.com', r'\1www.bilibili.com', url, flags=_re.IGNORECASE)
    return url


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
                "vcodec": "h264",
                "acodec": "aac",
                "label": f"{height}p MP4" if height else "MP4",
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
        "modes": [
            {"value": "video_audio", "label": "视频+音频"},
        ],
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

        key = f"{height}_{ext}_{vcodec}"
        if key in seen:
            continue
        seen.add(key)

        formats.append({
            "format_id": format_id,
            "ext": ext,
            "resolution": resolution,
            "height": height,
            "filesize": filesize,
            "vcodec": vcodec,
            "acodec": acodec,
            "label": f"{label} {ext.upper()} ({_format_filesize(filesize)})" if label else f"{ext.upper()} ({_format_filesize(filesize)})",
        })

    formats.sort(key=lambda x: x["height"] or 0, reverse=True)
    return formats


def _build_ydl_opts(url: str, extra: dict = None) -> dict:
    opts = {
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 30,
        "noprogress": True,
        "no_color": True,
    }
    if extra:
        opts.update(extra)
    return opts


def extract_info(url: str) -> dict:
    url = _normalize_url(url)
    if _is_douyin(url):
        return _douyin_extract_info(url)
    if _is_bilibili(url):
        return _bilibili_extract_info(url)

    ydl_opts = _build_ydl_opts(url, {
        "extract_flat": False,
        "skip_download": True,
        "format_sort": ["res", "codec:avc"],
    })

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
        "modes": [
            {"value": "video_audio", "label": "视频+音频"},
            {"value": "video_only", "label": "仅视频"},
            {"value": "audio_only", "label": "仅音频"},
        ],
    }


def get_direct_url(url: str, format_id: str) -> dict:
    if _is_douyin(url):
        return _douyin_get_direct_url(url, format_id)
    if _is_bilibili(url):
        info = _bilibili_extract_info(url)
        for f in info["formats"]:
            if f["format_id"] == format_id:
                return {"direct_url": f["_video_url"], "ext": "mp4", "filesize": None}
        raise ValueError(f"未找到格式 {format_id}")

    ydl_opts = _build_ydl_opts(url, {"skip_download": True})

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


def _ydl_download_video_audio(url: str, format_id: str) -> tuple:
    output_template = os.path.join(DOWNLOAD_DIR, "%(title).100s_%(id)s.%(ext)s")

    ydl_opts = _build_ydl_opts(url, {
        "format": format_id,
        "outtmpl": output_template,
        "socket_timeout": 60,
        "retries": 3,
        "fragment_retries": 3,
    })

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


def _ydl_download_video_only(url: str, format_id: str) -> tuple:
    output_template = os.path.join(DOWNLOAD_DIR, "%(title).100s_%(id)s.%(ext)s")

    ydl_opts = _build_ydl_opts(url, {
        "format": f"{format_id}+bestaudio",
        "outtmpl": output_template,
        "socket_timeout": 60,
        "retries": 3,
        "fragment_retries": 3,
        "postprocessors": [{"key": "FFmpegVideoRemuxer", "preferedformat": "mp4"}],
    })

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


def _ydl_download_audio_only(url: str, format_id: str) -> tuple:
    output_template = os.path.join(DOWNLOAD_DIR, "%(title).100s_%(id)s.%(ext)s")

    ydl_opts = _build_ydl_opts(url, {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "socket_timeout": 60,
        "retries": 3,
        "fragment_retries": 3,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "m4a",
        }],
    })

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


_DOWNLOAD_STRATEGIES = {
    ("bilibili", DownloadMode.VIDEO_AUDIO): _bilibili_download_video_audio,
    ("bilibili", DownloadMode.VIDEO_ONLY): _bilibili_download_video_only,
    ("bilibili", DownloadMode.AUDIO_ONLY): _bilibili_download_audio_only,
    ("douyin", DownloadMode.VIDEO_AUDIO): _douyin_download,
    ("douyin", DownloadMode.VIDEO_ONLY): _douyin_download,
    ("douyin", DownloadMode.AUDIO_ONLY): _douyin_download,
    ("default", DownloadMode.VIDEO_AUDIO): _ydl_download_video_audio,
    ("default", DownloadMode.VIDEO_ONLY): _ydl_download_video_only,
    ("default", DownloadMode.AUDIO_ONLY): _ydl_download_audio_only,
}


def _get_platform_key(url: str) -> str:
    if _is_bilibili(url):
        return "bilibili"
    if _is_douyin(url):
        return "douyin"
    return "default"


def download_video(url: str, format_id: str, mode: DownloadMode = DownloadMode.VIDEO_AUDIO) -> tuple:
    key = _get_platform_key(url)
    strategy = _DOWNLOAD_STRATEGIES.get((key, mode)) or _DOWNLOAD_STRATEGIES[("default", mode)]
    return strategy(url, format_id)
