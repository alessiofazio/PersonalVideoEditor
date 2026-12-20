"""Sei campioni diversi della bozza. Solo il PNG di controllo contiene la guida."""
from common import ffmpeg


def samples(t):
    length = t["durationInFrames"]
    cuts = sorted(t["clips"][1:], key=lambda c: (not c["flash"], -c["durationInFrames"]))
    titles = sorted(t["titles"], key=lambda title: title["type"] != "hero")
    lockup = (titles[0]["startFrame"] + min(9, titles[0]["durationInFrames"] - 1)
              if titles else length // 2)
    if t["captions"]:
        word = max(t["captions"], key=lambda w: len(w["text"]))
        safe = round((word["startMs"] + word["endMs"]) * t["fps"] / 2000)
    else:
        safe = lockup + 1 if titles else length * 4 // 5
    targets = [
        ("apertura", 0), ("chiusura", length - 1), ("lockup", lockup),
        ("taglio-1", cuts[0]["startFrame"] if cuts else length // 4),
        ("taglio-2", cuts[1]["startFrame"] if len(cuts) > 1 else length * 2 // 3),
        ("safe-zone", safe),
    ]
    used, chosen = set(), {}
    for label, target in targets:
        target = min(length - 1, max(0, target))
        idx = next(i for d in range(6) for i in [target + d, target - d]
                   if 0 <= i < length and i not in used)
        used.add(idx)
        chosen[label] = idx
    return dict(sorted(chosen.items(), key=lambda item: item[1]))


def extract(t, draft):
    safe = t["style"]["safe"]
    guide = (f"drawbox=x=iw*{safe['x']}:y=ih*{safe['top']}:w=iw*{1 - 2*safe['x']}:"
             f"h=ih*{1 - safe['top'] - safe['bottom']}:color=cyan@0.9:t=2")
    outputs = []
    for index, (label, frame) in enumerate(samples(t).items(), 1):
        output = draft.parent / f"{index:02d}-{label}-f{frame}.png"
        effect = ["-vf", guide] if label == "safe-zone" else []
        ffmpeg("-ss", f"{frame/t['fps']:.9f}", "-i", draft, *effect,
               "-frames:v", "1", "-update", "1", output)
        if not output.is_file() or output.stat().st_size == 0:
            raise ValueError(f"Estrazione fallita: {output}")
        outputs.append(output)
    return outputs
