"""Remotion riceve una copia della timeline e solo gli asset che utilizza."""
from contextlib import contextmanager
from fractions import Fraction
from pathlib import Path
import secrets
import shutil
from tempfile import TemporaryDirectory
from common import TIMELINE, digest, ffmpeg, load, run, save
from extract_qc_frames import extract, samples
from probe_media import probe
from timeline import assets, validate

CLI = ("node", "node_modules/@remotion/cli/remotion-cli.js")
REVIEW = Path("work/review.json")


def fingerprint(paths):
    files = [TIMELINE, Path("package-lock.json"), *paths]
    for folder in ("src", "scripts"):
        files.extend(p for p in Path(folder).rglob("*") if p.suffix in {".ts", ".tsx", ".css", ".py", ".mjs"})
    return {p.as_posix(): digest(p) for p in sorted(files)}


@contextmanager
def stage(paths):
    with TemporaryDirectory(dir="work") as tmp:
        base = Path(tmp).resolve().relative_to(Path.cwd())
        public = base / "public"
        for path in paths:
            target = public / path
            target.parent.mkdir(parents=True, exist_ok=True)
            try:
                target.hardlink_to(path)
            except OSError:
                shutil.copyfile(path, target)
        shutil.copyfile(TIMELINE, base / "timeline.json")
        yield base, [f"--props={base.as_posix()}/timeline.json", f"--public-dir={public.as_posix()}"]


def verify_video(path, t, scale):
    media = probe(path)
    video, audio = media["video"], media["audio"]
    if not (video and audio and video["codec_name"] == "h264" and audio["codec_name"] == "aac"
            and video["width"] == t["width"] * scale and video["height"] == t["height"] * scale
            and Fraction(video["avg_frame_rate"]) == t["fps"]
            and int(video.get("nb_frames", -1)) == t["durationInFrames"]):
        raise ValueError(f"Export non conforme a formato, durata o codec richiesti: {path}")


def encode(t, paths, output, *, draft):
    settings = t["export"]
    scale = 0.5 if draft else 1
    effects_flags = ["--gl=swangle", "--concurrency=2"] if any(clip.get("look") for clip in t["clips"]) else []
    with stage(paths) as (base, flags):
        video = base / "render.mp4"
        run(*CLI, "render", "src/index.tsx", "PersonalEditor", video, *flags, *effects_flags,
            f"--codec={settings['codec']}", f"--audio-codec={settings['audioCodec']}",
            f"--crf={25 if draft else settings['crf']}", f"--scale={scale}",
            "--enforce-audio-track", f"--is-production={'false' if draft else 'true'}")
        ready = base / "ready.mp4"
        ffmpeg("-i", video, "-map", "0:v:0", "-map", "0:a:0", "-c", "copy", "-movflags", "+faststart", ready)
        verify_video(ready, t, scale)
        output.parent.mkdir(parents=True, exist_ok=True)
        if output.exists():
            raise ValueError(f"File già esistente: {output}")
        ready.rename(output)
    print(f"OK  {output.as_posix()}")


def approved(review, token, t, current):
    if not token or token != review["id"]:
        raise ValueError("Occorre l'approvazione esplicita dell'ultima bozza con --approve ID.")
    if current != review["inputs"]:
        raise ValueError("Timeline, codice o asset modificati. Genera una nuova bozza e ripeti il QC.")
    draft = Path("output/drafts") / token / "draft.mp4"
    required = [draft] + [draft.parent / f"{i:02d}-{label}-f{frame}.png"
                          for i, (label, frame) in enumerate(samples(t).items(), 1)]
    if not all(path.is_file() and review["outputs"].get(path.name) == digest(path) for path in required):
        raise ValueError("Bozza o sei PNG QC incompleti o modificati. Rigenera la bozza.")
    return Path("output/final") / f"edit-{token}.mp4"


def render(options):
    action = options.action
    if action == "draft" and not options.confirm_timeline:
        raise ValueError("Prima conferma la timeline. Solo dopo usa --confirm-timeline.")
    if action == "final" and (not options.approve or not REVIEW.exists()):
        raise ValueError("Render bloccato. Servono bozza, sei PNG e approvazione esplicita con --approve ID.")
    t = load(TIMELINE)
    validate(t)
    paths = assets(t)
    if action == "studio":
        with stage(paths) as (_, flags):
            run(*CLI, "studio", "src/index.tsx", *flags)
        return
    current = fingerprint(paths)
    if action == "draft":
        token = secrets.token_hex(6)
        draft = Path("output/drafts") / token / "draft.mp4"
        encode(t, paths, draft, draft=True)
        outputs = [draft, *extract(t, draft)]
        if current != fingerprint(paths):
            raise ValueError("Input modificati durante il render. Ripeti la bozza.")
        save(REVIEW, {"id": token, "inputs": current, "outputs": {p.name: digest(p) for p in outputs}})
        print(f"Controlla bozza e sei PNG in {draft.parent.as_posix()}. ID da approvare: {token}")
    else:
        target = approved(load(REVIEW), options.approve, t, current)
        if target.exists():
            raise ValueError("Questa bozza è già stata esportata.")
        encode(t, paths, target, draft=False)
