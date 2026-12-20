"""Scene su clip già normalizzate e video di riferimento al frame rate originale."""
from pathlib import Path
from common import ffmpeg, save


def detect_scenes(clips, references, *, split=False, skip=False):
    from scenedetect import ContentDetector, SceneManager, open_video

    result = {}
    for item in ([] if skip else clips + references):
        path = item["src"]
        scenes = []
        manager = SceneManager()
        if "contentRegion" in item:
            manager.crop = tuple(item["contentRegion"])
        manager.add_detector(ContentDetector())
        video = open_video(path)
        try:
            manager.detect_scenes(video=video)
        finally:
            video.close()
        for index, (start, end) in enumerate(manager.get_scene_list(start_in_scene=True)):
            entry = {"startFrame": start.frame_num, "endFrame": end.frame_num,
                     "startSeconds": start.seconds, "endSeconds": end.seconds}
            if split and "original" in item:
                target = Path("work/scenes") / f"{Path(path).stem}-{index:04d}.mp4"
                target.parent.mkdir(parents=True, exist_ok=True)
                ffmpeg("-ss", entry["startSeconds"], "-i", path, "-t",
                       entry["endSeconds"] - entry["startSeconds"], "-c:v", "libx264",
                       "-pix_fmt", "yuv420p", "-c:a", "aac", target)
                entry["file"] = target.as_posix()
            scenes.append(entry)
        result[path] = scenes
    save("data/scenes.json", result)
    return result
