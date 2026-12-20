"""Inventario dei soli file multimediali, senza incorporare tag privati."""
import json
from pathlib import Path
from common import VIDEO, AUDIO, local, run, save


def probe(path):
    raw = json.loads(run("ffprobe", "-v", "error", "-of", "json", "-show_entries",
                         "format=duration,size:stream=codec_type,codec_name,width,height,"
                         "avg_frame_rate,nb_frames,duration,sample_rate,channels:stream_disposition=attached_pic:"
                         "stream_side_data=rotation",
                         path, capture=True))
    streams = raw.get("streams", [])
    video = next((s for s in streams if s["codec_type"] == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    fmt = raw.get("format", {})
    seconds = float((video or {}).get("duration") or fmt.get("duration") or 0)
    if seconds <= 0 or not (video or audio):
        raise ValueError(f"Durata o stream non validi: {path}")
    return {"src": Path(path).as_posix(), "seconds": seconds, "bytes": int(fmt["size"]),
            "video": video, "audio": audio}


def ingest():
    items = {}
    for kind, directory, extensions in [
        ("clips", "input", VIDEO), ("audio", "assets/audio", AUDIO), ("reference", "reference", VIDEO)
    ]:
        items[kind] = []
        for path in sorted(Path(directory).rglob("*")):
            if path.is_file() and path.suffix.lower() in extensions:
                entry = probe(local(path.as_posix(), directory, extensions))
                if not entry["audio" if kind == "audio" else "video"]:
                    raise ValueError(f"Stream incompatibile con {directory}: {path}")
                items[kind].append(entry)
    save("data/media_probe.json", items)
    return items
