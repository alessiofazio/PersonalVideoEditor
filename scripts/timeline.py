"""Il contratto JSON è l'unico input editoriale della composizione."""
from fractions import Fraction
from jsonschema import Draft202012Validator
from common import SCHEMA, AUDIO, local, load
from probe_media import probe


def build(clips, scenes, transcript, beats, options, size):
    fps = options.fps
    offset = 0
    shots, captions = [], []
    for clip in clips:
        src, frames = clip["src"], clip["frames"]
        cuts = {0, frames}
        if options.split_scenes:
            cuts.update(s["startFrame"] for s in scenes[src] if 0 < s["startFrame"] < frames)
        cuts = sorted(cuts)
        for start, end in zip(cuts, cuts[1:]):
            shots.append({"src": src, "startFrame": offset + start, "trimBefore": start,
                          "durationInFrames": end - start, "volume": 1, "transition": "cut",
                          "flash": bool(options.flash_cuts and shots)})
        base = round(offset * 1000 / fps)
        limit = round((offset + frames) * 1000 / fps)
        for word in transcript[src]["words"]:
            start = max(base, base + word["startMs"], captions[-1]["endMs"] if captions else 0)
            end = min(limit, base + word["endMs"])
            if end > start:
                captions.append({**word, "startMs": start, "endMs": end,
                                 "timestampMs": (start + end) // 2})
        offset += frames
    beat_frames = sorted({round(t * fps / 1000) for t in beats["beatsMs"]})
    vertical = size[0] < size[1]
    return {
        "version": 1, "width": size[0], "height": size[1], "fps": fps, "durationInFrames": offset,
        "clips": shots, "captions": captions, "titles": [],
        "music": {"src": beats["src"], "volume": 0.18} if beats["src"] else None,
        "beatFrames": [t for t in beat_frames if t < offset],
        "style": {"sans": options.sans, "script": options.script, "foreground": "#FFF9EF",
                  "accent": "#FB985D", "background": "#101117", "gradient": True,
                  "safe": {"x": 0.1, "top": 0.12 if vertical else 0.08, "bottom": 0.2 if vertical else 0.1}},
        "export": {"codec": "h264", "audioCodec": "aac", "crf": 17},
    }


def validate(timeline):
    schema = load(SCHEMA)
    Draft202012Validator.check_schema(schema)
    error = next(Draft202012Validator(schema).iter_errors(timeline), None)
    if error:
        raise ValueError(f"Timeline {error.json_path}: {error.message}")
    length = timeline["durationInFrames"]
    end = 0
    for clip in timeline["clips"]:
        if clip["startFrame"] != end:
            raise ValueError("Le clip devono essere consecutive, in ordine e senza sovrapposizioni.")
        end += clip["durationInFrames"]
    if end != length:
        raise ValueError("La durata non coincide con la somma delle clip.")
    for title in timeline["titles"]:
        if title["startFrame"] + title["durationInFrames"] > length:
            raise ValueError(f"Titolo fuori timeline: {title['text']}")
    if timeline["beatFrames"] != sorted(timeline["beatFrames"]) or any(t >= length for t in timeline["beatFrames"]):
        raise ValueError("Beat fuori timeline o non ordinati.")
    end = 0
    for word in timeline["captions"]:
        if not end <= word["startMs"] < word["endMs"] <= round(length * 1000 / timeline["fps"]):
            raise ValueError(f"Caption fuori intervallo o sovrapposta: {word['text']}")
        end = word["endMs"]
        if word["timestampMs"] is not None and not word["startMs"] <= word["timestampMs"] <= end:
            raise ValueError("timestampMs esterno alla parola.")
    for role in ("sans", "script"):
        local(timeline["style"][role], "assets/fonts", {".otf", ".ttf"}, exists=False)
    if timeline["music"]:
        local(timeline["music"]["src"], "assets/audio", AUDIO, exists=False)


def assets(timeline):
    """Verifica anche i glifi per evitare fallback silenziosi del browser."""
    from fontTools.ttLib import TTFont, TTLibError
    paths = set()
    for role in ("sans", "script"):
        texts = [w["text"] for w in timeline["captions"]] if role == "sans" else []
        for title in timeline["titles"]:
            if title["type"] == "hero":
                texts.extend([title["text"]] if role == "script" else [title["before"], title["after"]])
            elif role == "sans":
                texts.append(title["text"])
        if not any(texts):
            continue
        path = local(timeline["style"][role], "assets/fonts", {".ttf", ".otf"})
        try:
            with TTFont(path) as font:
                cmap = font.getBestCmap() or {}
                missing = sorted({c for text in texts for c in text if not c.isspace() and ord(c) not in cmap})
        except TTLibError as exc:
            raise ValueError(f"Font non valido: {path}") from exc
        if missing:
            raise ValueError(f"{path} non contiene i glifi: {''.join(missing)}")
        paths.add(path)
    if timeline["music"]:
        music = local(timeline["music"]["src"], "assets/audio", AUDIO)
        if not probe(music)["audio"]:
            raise ValueError(f"Nessun audio in {music}")
        paths.add(music)
    sources = {}
    for clip in timeline["clips"]:
        path = local(clip["src"], "work/normalized", {".mp4"})
        if path not in sources:
            video = probe(path)["video"]
            if (not video or video["width"] != timeline["width"] or video["height"] != timeline["height"]
                    or Fraction(video["avg_frame_rate"]) != timeline["fps"]):
                raise ValueError(f"Formato o fps incompatibili: {path}")
            sources[path] = int(video["nb_frames"])
        if clip["trimBefore"] + clip["durationInFrames"] > sources[path]:
            raise ValueError(f"Taglio oltre la fine della clip: {path}")
        paths.add(path)
    return sorted(paths)
