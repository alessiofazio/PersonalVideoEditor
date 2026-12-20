"""Analisi della traccia musicale selezionata sulla stessa origine temporale del montaggio."""
from pathlib import Path
from tempfile import TemporaryDirectory
from common import AUDIO, ffmpeg, local, save


def select_music(audio, options):
    if options.no_music or (not options.music and not audio):
        return None
    if options.music:
        return local(options.music, "assets/audio", AUDIO).as_posix()
    if len(audio) > 1:
        raise ValueError("Scegli una traccia con --music assets/audio/nome.wav oppure --no-music.")
    return audio[0]["src"]


def analyze_beats(music):
    result = {"src": music, "bpm": None, "beatsMs": [], "onsetsMs": []}
    if music:
        import librosa
        import soundfile
        with TemporaryDirectory(dir="work") as tmp:
            wav = Path(tmp) / "music.wav"
            ffmpeg("-i", music, "-vn", "-ac", "1", "-ar", "22050", wav)
            y, sr = soundfile.read(wav, dtype="float32")
        envelope = librosa.onset.onset_strength(y=y, sr=sr)
        tempo, beats = librosa.beat.beat_track(onset_envelope=envelope, sr=sr, units="time")
        onsets = librosa.onset.onset_detect(onset_envelope=envelope, sr=sr, units="time")
        result.update(bpm=round(float(tempo[0]), 2) if len(beats) else None,
                      beatsMs=[round(t * 1000) for t in beats],
                      onsetsMs=[round(t * 1000) for t in onsets])
    save("data/beats.json", result)
    return result
