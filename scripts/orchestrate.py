"""Orchestratore locale Personal Video Editor. Eseguire con la .venv del progetto."""
import argparse
import importlib
from importlib.metadata import version
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from analyze_beats import analyze_beats, select_music
from common import EXAMPLE, ROOT, TIMELINE, configure, load, run, save
from detect_scenes import detect_scenes
from normalize_clips import normalize
from probe_media import ingest
from render import CLI, render
from timeline import assets, build, validate
from transcribe import transcribe


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("probe", help="Inventario di input, musica e riferimenti")
    analyze = commands.add_parser("analyze", help="Da materiali sorgente a data/timeline.json")
    analyze.add_argument("--format", choices=["9:16", "16:9"], default="9:16")
    analyze.add_argument("--fps", type=int, choices=[24, 25, 30, 50, 60], default=30)
    analyze.add_argument("--fit", choices=["crop", "letterbox"], default="crop")
    analyze.add_argument("--trim-start", type=float, default=0, help="Secondi iniziali da saltare per clip")
    analyze.add_argument("--trim-end", type=float, help="Estremo finale in secondi, escluso")
    analyze.add_argument("--lut", help="assets/luts/nome.cube")
    analyze.add_argument("--remove-silence", action="store_true", help="Richiede auto-editor")
    scenes = analyze.add_mutually_exclusive_group()
    scenes.add_argument("--no-scenes", action="store_true")
    scenes.add_argument("--split-scenes", action="store_true")
    music = analyze.add_mutually_exclusive_group()
    music.add_argument("--music")
    music.add_argument("--no-music", action="store_true")
    analyze.add_argument("--no-transcript", action="store_true")
    analyze.add_argument("--language", choices=["auto", "it", "en"], default="auto")
    analyze.add_argument("--model", choices=["tiny", "base", "small", "medium", "large-v3"], default="small")
    analyze.add_argument("--align", choices=["native", "whisperx"], default="native")
    analyze.add_argument("--sans", default="assets/fonts/Sans.ttf")
    analyze.add_argument("--script", default="assets/fonts/Script.ttf")
    analyze.add_argument("--flash-cuts", action="store_true")
    analyze.add_argument("--replace", action="store_true", help="Rigenera anche una timeline già esistente")
    assemble = commands.add_parser("assemble", help="Ricostruisci la timeline dai JSON di analisi")
    assemble.add_argument("--replace", action="store_true", help="Sostituisci la timeline corrente")
    check = commands.add_parser("validate", help="Verifica schema, tempi e opzionalmente asset")
    check.add_argument("--example", action="store_true")
    check.add_argument("--assets", action="store_true")
    commands.add_parser("studio", help="Apri Remotion Studio con la timeline corrente")
    draft = commands.add_parser("draft", help="Genera anteprima al 50% e sei PNG")
    draft.add_argument("--confirm-timeline", action="store_true")
    final = commands.add_parser("final", help="Esporta solo dopo verifica e approvazione della bozza")
    final.add_argument("--approve", metavar="ID", help="ID della bozza approvata dall'utente")
    commands.add_parser("smoke", help="Verifica ambiente, esempio, TypeScript e bundle senza rendering")
    commands.add_parser("test", help="Test isolati, incluse clip sintetiche temporanee")
    return parser.parse_args()


def check_replace(options):
    if TIMELINE.exists() and not options.replace:
        raise ValueError(f"{TIMELINE} già presente. Salvala prima di rigenerare con --replace.")


def assemble(options):
    check_replace(options)
    config = load("data/analysis.json")
    timeline = build(load("data/normalized.json"), load("data/scenes.json"), load("data/transcript.json"),
                     load("data/beats.json"), argparse.Namespace(**config), config["size"])
    validate(timeline)
    if TIMELINE.exists():
        shutil.copyfile(TIMELINE, "work/timeline.previous.json")
    save(TIMELINE, timeline)
    print("Rivedi clip, parole, titoli e musica. Conferma la timeline prima della bozza.")


def analyze(options):
    check_replace(options)
    if not math.isfinite(options.trim_start) or options.trim_start < 0 or (
        options.trim_end is not None and
        (not math.isfinite(options.trim_end) or options.trim_end <= options.trim_start)
    ):
        raise ValueError("Intervallo di taglio non valido.")
    ingest()
    inventory = load("data/media_probe.json")
    if not inventory["clips"]:
        raise ValueError("Nessuna clip in input/. Aggiungi almeno un video.")
    music = select_music(inventory["audio"], options)
    size = (1080, 1920) if options.format == "9:16" else (1920, 1080)
    # Un'analisi interrotta non deve mescolare dati di due sessioni.
    Path("data/analysis.json").unlink(missing_ok=True)
    normalize(inventory["clips"], options, size)
    clips = load("data/normalized.json")
    detect_scenes(clips, inventory["reference"], split=options.split_scenes, skip=options.no_scenes)
    transcribe(clips, options)
    analyze_beats(music)
    save("data/analysis.json", {"size": size, "fps": options.fps, "split_scenes": options.split_scenes,
                                "flash_cuts": options.flash_cuts, "sans": options.sans, "script": options.script})
    assemble(options)


def smoke():
    if Path(sys.prefix).resolve() != (ROOT / ".venv").resolve() or sys.version_info < (3, 10):
        raise ValueError("Usa Python 3.10+ della .venv del progetto.")
    print("Python", sys.version.split()[0], "(.venv)")
    for tool in ("ffmpeg", "ffprobe"):
        print(run(tool, "-version", capture=True).splitlines()[0])
    for name in ("faster_whisper", "scenedetect", "librosa", "soundfile", "fontTools", "jsonschema"):
        importlib.import_module(name)
        print(name, version(name))
    run(sys.executable, "-m", "pip", "check")
    validate(load(EXAMPLE))
    print("Schema e timeline di esempio validi")
    run("node", "node_modules/typescript/bin/tsc", "--noEmit")
    print("TypeScript OK")
    with tempfile.TemporaryDirectory(dir="work") as tmp:
        bundle = Path(tmp).resolve().relative_to(ROOT) / "bundle"
        run(*CLI, "bundle", "src/index.tsx", f"--out-dir={bundle.as_posix()}", "--log=error")
        if not (bundle / "index.html").is_file():
            raise ValueError("Bundle Remotion mancante.")
    print("Bundle Remotion OK. Nessun render.")


def main():
    configure()
    options = arguments()
    if options.action == "probe":
        ingest()
    elif options.action == "analyze":
        analyze(options)
    elif options.action == "assemble":
        assemble(options)
    elif options.action == "validate":
        t = load(EXAMPLE if options.example else TIMELINE)
        validate(t)
        if options.assets:
            assets(t)
        print("Timeline valida")
    elif options.action == "smoke":
        smoke()
    elif options.action == "test":
        run(sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v")
    else:
        if options.action == "final" and options.approve and not re.fullmatch("[a-f0-9]{12}", options.approve):
            raise ValueError("ID bozza non valido.")
        render(options)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Errore: {exc}")
