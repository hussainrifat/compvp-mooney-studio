"""Turn my one-take narration (video/voice/voice_full.m4a) into five scene clips for make_video.py.

1. cut the take into the 5 scenes at the 4 longest pauses (ffmpeg silencedetect)
2. per scene: high-pass (rumble), shorten pauses longer than 0.4 s to 0.4 s, normalise loudness
3. only if needed: speed all scenes up by the same factor (pitch-preserving atempo) to fit into 60 s

Writes video/build/voice_scene{1..5}.wav
"""
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg

HERE = Path(__file__).resolve().parent
SRC = HERE / "video/voice/voice_full.m4a"
BUILD = HERE / "video/build"
FF = imageio_ffmpeg.get_ffmpeg_exe()

# set by hand if the automatic split fails (speech start, 4 pause middles, speech end);
# final take (2026-11-29): the scene pauses are 0.9-1.4 s, made of shorter pieces
MANUAL_CUTS = [0.6, 10.55, 19.45, 28.8, 44.4, 55.6]
TARGET_TOTAL = 59.5            # max video length (s) incl. the 0.3 s pause make_video adds per scene
PAUSE = 1.2                    # must match make_video.PAUSE
# trim only the silence at the start and end of each scene; natural pauses inside stay
TRIM = "silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.15"
CLEAN = f"highpass=f=80,{TRIM},areverse,{TRIM},areverse"


def run(args):
    return subprocess.run([FF, "-hide_banner", "-y", *args], capture_output=True, text=True)


def length(path):
    out = run(["-i", str(path), "-f", "null", "-"]).stderr
    h, m, s = re.findall(r"time=(\d+):(\d+):([\d.]+)", out)[-1]
    return int(h) * 3600 + int(m) * 60 + float(s)


def scene_cuts(n_scenes=5):
    """Speech start/end and the middle of the n-1 longest pauses in between."""
    if MANUAL_CUTS:
        return MANUAL_CUTS
    out = run(["-i", str(SRC), "-af", "silencedetect=noise=-40dB:d=0.7", "-f", "null", "-"]).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    total = length(SRC)
    merged = []                                   # join pauses that touch (gap < 0.1 s)
    for s, e in zip(starts, ends + [total] * (len(starts) - len(ends))):
        if merged and s - merged[-1][1] < 0.1:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))
    first = next((e for s, e in merged if s < 0.05), 0.0)
    last = next((s for s, e in merged if e > total - 0.5), total)
    inner = [(s, e) for s, e in merged if s > first and e <= last]
    breaks = sorted(sorted(inner, key=lambda p: p[1] - p[0])[-(n_scenes - 1):])
    print("scene breaks at", [f"{s:.1f}-{e:.1f}s" for s, e in breaks])
    if len(breaks) != n_scenes - 1:
        raise SystemExit(f"found {len(breaks)} breaks, expected {n_scenes - 1}: set MANUAL_CUTS")
    return [max(first - 0.1, 0)] + [(s + e) / 2 for s, e in breaks] + [min(last + 0.1, total)]


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    CUTS = scene_cuts()
    cleaned = []
    for i, (a, b) in enumerate(zip(CUTS[:-1], CUTS[1:]), start=1):
        tmp = BUILD / f"voice_clean{i}.wav"
        run(["-i", str(SRC), "-af", f"atrim=start={a}:end={b},asetpts=PTS-STARTPTS,{CLEAN}",
             "-ar", "48000", "-ac", "1", str(tmp)])
        cleaned.append(tmp)
    # a separately recorded replacement for one scene: video/voice/sceneN.<ext> (e.g. scene5.m4a)
    for i in range(1, len(cleaned) + 1):
        for f in sorted(SRC.parent.glob(f"scene{i}.*")):
            run(["-i", str(f), "-af", CLEAN, "-ar", "48000", "-ac", "1", str(cleaned[i - 1])])
            print(f"scene {i}: using {f.name}")
    lengths = [length(p) for p in cleaned]
    factor = max(sum(lengths) / (TARGET_TOTAL - PAUSE * len(lengths)), 1.0)
    print("scene lengths after pause trimming:", [round(x, 1) for x in lengths],
          "| total", round(sum(lengths), 1), "s | speed factor", round(factor, 3))
    for i, tmp in enumerate(cleaned, start=1):
        out = BUILD / f"voice_scene{i}.wav"
        run(["-i", str(tmp), "-af", f"atempo={factor:.4f},loudnorm=I=-16:TP=-1.5:LRA=11",
             "-ar", "48000", "-ac", "1", str(out)])
        print(out.name, round(length(out), 2), "s")


if __name__ == "__main__":
    main()
