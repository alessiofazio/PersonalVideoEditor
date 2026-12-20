"""Trascrizione multilingue. Il timing rimane locale alla clip fino all'assemblaggio."""
from common import save


def align(segments, src, language, models):
    try:
        import whisperx
    except ImportError as exc:
        raise ValueError("Per --align whisperx installa l'extra whisperx in .venv.") from exc
    if language not in models:
        models[language] = whisperx.load_align_model(language_code=language, device="cpu")
    model, metadata = models[language]
    result = whisperx.align([{"start": s.start, "end": s.end, "text": s.text} for s in segments],
                            model, metadata, whisperx.load_audio(src), "cpu")
    words = result["word_segments"]
    if any("start" not in w or "end" not in w for w in words):
        raise ValueError(f"WhisperX non ha allineato tutte le parole di {src}. Verifica la lingua.")
    return [(w["word"], w["start"], w["end"], w.get("score")) for w in words]


def transcribe(clips, options):
    results = {}
    model = None
    aligners = {}
    for clip in clips:
        src = clip["src"]
        if options.no_transcript or not clip["hasAudio"]:
            results[src] = {"language": None, "words": []}
            continue
        if model is None:
            from faster_whisper import WhisperModel
            model = WhisperModel(options.model, device="cpu", compute_type="int8",
                                 download_root="work/models/whisper")
        segments, info = model.transcribe(src, language=None if options.language == "auto" else options.language,
                                          word_timestamps=True, vad_filter=True)
        segments = list(segments)
        if segments and options.align == "whisperx":
            words = align(segments, src, info.language, aligners)
        else:
            words = [(w.word, w.start, w.end, w.probability) for s in segments for w in s.words or []]
        results[src] = {"language": info.language, "words": [
            {"text": word, "startMs": round(start * 1000), "endMs": round(end * 1000),
             "confidence": None if score is None else max(0, min(1, float(score)))}
            for word, start, end, score in words if word.strip() and end > start]}
    save("data/transcript.json", results)
    return results
