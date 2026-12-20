"""Percorsi relativi alla root e interfaccia a FFmpeg, senza shell."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TIMELINE = Path("data/timeline.json")
EXAMPLE = Path("data/timeline.example.json")
SCHEMA = Path("schemas/timeline.schema.json")
VIDEO = {".mp4", ".mov", ".mkv", ".avi", ".m4v", ".webm", ".mxf"}
AUDIO = {".wav", ".mp3", ".aac", ".m4a", ".flac", ".ogg", ".aiff", ".opus"}


def configure():
    os.chdir(ROOT)
    # Include i binari opzionali in .venv anche senza attivazione da shell.
    paths = [str(Path(sys.executable).parent), os.environ.get("PATH", "")]
    if os.name == "nt":
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            try:
                paths.append(os.path.expandvars(winreg.QueryValueEx(key, "Path")[0]))
            except FileNotFoundError:
                pass
    os.environ["PATH"] = os.pathsep.join(paths)
    os.environ.setdefault("HF_HOME", str(Path("work/cache/huggingface").resolve()))
    os.environ.setdefault("TORCH_HOME", str(Path("work/cache/torch").resolve()))
    os.environ.setdefault("NUMBA_CACHE_DIR", str(Path("work/cache/numba").resolve()))
    Path("work").mkdir(exist_ok=True)


def local(value, folder, extensions, *, exists=True):
    """Accetta solo asset locali, anche quando il JSON viene modificato a mano."""
    path = Path(value)
    base = Path(folder).resolve()
    if (path.is_absolute() or path.drive or ".." in path.parts
            or not base.is_relative_to(Path.cwd()) or not path.resolve().is_relative_to(base)
            or path.suffix.lower() not in extensions or any(c in str(value) for c in ":?#%\\")):
        raise ValueError(f"Percorso non ammesso in {folder}: {value}")
    if exists and not path.is_file():
        raise ValueError(f"Asset mancante: {value}")
    return path


def read(path):
    return Path(path).read_text(encoding="utf-8-sig")


def load(path):
    return json.loads(read(path))


def save(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    contents = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as f:
        f.write(contents + "\n")
    Path(f.name).replace(path)
    print(f"OK  {path.as_posix()}")


def digest(path):
    sha = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def run(*args, capture=False):
    if not shutil.which(str(args[0])):
        raise ValueError(f"Comando assente: {args[0]}. Controlla PATH e dipendenze.")
    return subprocess.run(list(map(str, args)), check=True, stdout=subprocess.PIPE if capture else None,
                          encoding="utf-8", errors="replace").stdout


def ffmpeg(*args):
    run("ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y", *args)
