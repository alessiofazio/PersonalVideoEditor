"""Prepara copie a frame rate costante. Gli originali rimangono intatti."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
from common import digest, ffmpeg, local, run, save
from probe_media import probe


def content_region(video, width, height):
    """Escludi dalle statistiche di scena le bande aggiunte dal filtro pad."""
    w, h = video["width"], video["height"]
    if any(item.get("rotation", 0) % 180 for item in video.get("side_data_list", [])):
        w, h = h, w
    scale = min(width / w, height / h)
    x = max(0, (width - round(w * scale)) // 2)
    y = max(0, (height - round(h * scale)) // 2)
    return [x, y, width - x - 1, height - y - 1]


def normalize(clips, options, size):
    width, height = size
    folder = Path("work/normalized")
    folder.mkdir(parents=True, exist_ok=True)
    transform = (f"scale={width}:{height}:force_original_aspect_ratio=increase:force_divisible_by=2,"
                 f"crop={width}:{height}" if options.fit == "crop" else
                 f"scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                 f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black")
    results = []
    with TemporaryDirectory(dir="work") as tmp:
        filters = [f"fps={options.fps}", transform, "setsar=1"]
        if options.lut:
            lut = local(options.lut, "assets/luts", {".cube"})
            safe_lut = Path(tmp).resolve().relative_to(Path.cwd()) / "grade.cube"
            shutil.copyfile(lut, safe_lut)
            filters.append(f"lut3d=file={safe_lut.as_posix()}")
        for i, clip in enumerate(clips, 1):
            source = clip["src"]
            if options.remove_silence:
                if not clip["audio"]:
                    raise ValueError(f"Rimozione silenzi impossibile senza audio: {source}")
                target = Path(tmp) / f"cut-{i}.mp4"
                run("auto-editor", source, "--edit", "audio:threshold=4%", "--no-open", "-o", target)
                source = target
            args = []
            if options.trim_start:
                args.extend(["-ss", options.trim_start])
            if options.trim_end is not None:
                args.extend(["-t", options.trim_end - options.trim_start])
            temp = Path(tmp) / f"clip-{i:04d}.mp4"
            ffmpeg("-i", source, *args, "-map", "0:V:0", "-map", "0:a:0?", "-vf", ",".join(filters),
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                   "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
                   "-map_metadata", "-1", "-movflags", "+faststart", temp)
            meta = probe(temp)
            frames = int(meta["video"]["nb_frames"])
            # La timeline precedente continua a puntare ai suoi file anche dopo --replace.
            dest = folder / f"clip-{i:04d}-{digest(temp)[:16]}.mp4"
            temp.replace(dest)
            results.append({"original": clip["src"], "src": dest.as_posix(), "frames": frames,
                            "hasAudio": bool(meta["audio"]), "fps": options.fps})
            if options.fit == "letterbox":
                results[-1]["contentRegion"] = content_region(clip["video"], width, height)
    save("data/normalized.json", results)
    return results
