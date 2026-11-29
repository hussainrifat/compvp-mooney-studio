"""Part 2 deliverable: 1-minute summary video (mp4, H.264 + AAC, plays in VLC).

1. narration per scene: my own recording (video/build/voice_sceneN.wav from prepare_voice.py);
   fallback / --tts: macOS `say` (voice Samantha) -> video/build/sceneN.aiff
2. one 1920x1080 slide per scene (figures from Results/ and stimuli/, caption = narration)
3. ffmpeg (from imageio-ffmpeg): each slide is shown for the length of its narration + a short pause

Run:  .venv/bin/python make_video.py            (writes video/CompVP_Part2_summary.mp4)
      .venv/bin/python make_video.py --slides   (only audio + slides, no ffmpeg needed)
"""
import subprocess
import sys
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD = HERE / "video" / "build"
OUT = HERE / "video" / "CompVP_Part2_summary.mp4"
VOICE, RATE, PAUSE = "Samantha", 178, 1.2   # PAUSE: silent hold after each scene (s)
END_HOLD = 4.0

INK, MUTED, ACCENT = "#1f1f1e", "#6b6b66", "#155EEF"

# (title, narration shown as caption, text sent to the speech engine)
SCENES = [
    ("Mooney faces in a fly's eye",
     "Hi! In Part 1, I made Mooney versions of ten faces. Now I showed them to flyvis, a model of the fly's visual system."),
    ('Model, stimuli and timing',
     'It has forty-five thousand neurons and settles in half a second, so I measure seventy milliseconds after each image switch.'),
    ('SteadyState: original vs. Mooney',
     'Shown alone, original and Mooney look almost the same. The fly sees bright and dark patches, not a face.'),
    ('Order effect: a short-lived ghost',
     'But order matters, briefly. After a Mooney, its pattern lingers for about a hundred milliseconds. The other way round, almost nothing is left, because a Mooney is just a thresholded original.'),
    ('Take-aways',
     'This held in all ten best models. And the best model forgets fast: after a third of a second, the first image is gone.'),
]
SPOKEN = {"flyvis": "fly-vis", "Mi1": "M I 1", "Tm3": "T M 3", "T4 and T5": "T4 and T5",
          "0.89": "zero point eight nine", "0.3": "zero point three"}


def spoken(text):
    for a, b in SPOKEN.items():
        text = text.replace(a, b)
    return text


def duration(aiff):
    out = subprocess.run(["afinfo", str(aiff)], capture_output=True, text=True).stdout
    return float(next(l for l in out.splitlines() if "estimated duration" in l).split(":")[1].split()[0])


def img(path):
    return Image.open(path).convert("RGB")


def crop(im, box):  # box in fractions (left, top, right, bottom)
    w, h = im.size
    return im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))


def place(fig, im, rect):
    ax = fig.add_axes(rect)
    ax.imshow(im)
    ax.set_anchor("C")
    ax.axis("off")


def slide(i, title, caption):
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor="white")
    fig.text(0.04, 0.93, title, fontsize=34, color=INK, weight="bold", va="center")
    fig.add_artist(plt.Line2D([0.04, 0.2], [0.885, 0.885], color=ACCENT, lw=4))
    fig.text(0.96, 0.93, f"{i + 1}/{len(SCENES)}", fontsize=16, color=MUTED, ha="right", va="center")
    fig.text(0.5, 0.045, textwrap.fill(caption, 120), fontsize=16, color=MUTED, ha="center", va="center")

    if i == 0:
        place(fig, img(HERE / "stimuli/preview.png"), [0.04, 0.17, 0.92, 0.66])
        fig.text(0.04, 0.84, "CompVP Part 2  ·  Jakir Hussain Rifat  ·  simulated fly visual system (flyvis)",
                 fontsize=18, color=MUTED)
    elif i == 1:
        lines = ["flyvis: connectome-constrained model, 45,669 neurons, 64 cell types",
                 "Each image → 721 hexagonal photoreceptor columns",
                 "SteadyState: fade-in, 1 s, measured at the end",
                 "MooneyFirst / RGBFirst: 1st image 1 s, then 2nd image, measured 70 ms after the switch"]
        for k, line in enumerate(lines):
            fig.text(0.05, 0.82 - k * 0.05, "•  " + line, fontsize=19, color=INK)
        place(fig, img(HERE / "stimuli/timing_settle.png"), [0.1, 0.09, 0.8, 0.52])
    elif i == 2:
        place(fig, img(ROOT / "Results/SteadyState/face_053_Original.png"), [0.03, 0.49, 0.94, 0.37])
        place(fig, img(ROOT / "Results/SteadyState/face_053_Mooney.png"), [0.03, 0.1, 0.94, 0.37])
    elif i == 3:
        place(fig, img(ROOT / "Results/Summary/example_face_053.png"), [0.02, 0.09, 0.4, 0.78])
        place(fig, crop(img(ROOT / "Results/Summary/similarity.png"), (0.56, 0, 1, 0.94)),
              [0.43, 0.14, 0.55, 0.7])
    else:
        lines = [("Steady state:", "original and Mooney drive the network similarly (r ≈ 0.89);\n"
                  "activity follows local brightness, not faces."),
                 ("Order:", "Mooney → original leaves a Mooney 'ghost' in Mi1, Tm3, T4 for ~100 ms;\n"
                  "original → Mooney barely leaves a trace."),
                 ("Robust:", "the order asymmetry holds in all 10 best models;\nthe best model forgets the first image after ~0.3 s.")]
        for k, (head, body) in enumerate(lines):
            y = 0.74 - k * 0.2
            fig.text(0.08, y, head, fontsize=26, color=ACCENT, weight="bold", va="top")
            fig.text(0.27, y, body, fontsize=24, color=INK, va="top", linespacing=1.4)
    path = BUILD / f"slide{i + 1}.png"
    fig.savefig(path, dpi=100, facecolor="white")
    plt.close(fig)
    return path


def main(slides_only=False, use_tts=False):
    BUILD.mkdir(parents=True, exist_ok=True)
    parts = []
    for i, (title, caption) in enumerate(SCENES):
        own = BUILD / f"voice_scene{i + 1}.wav"          # my own narration (prepare_voice.py)
        if use_tts or not own.exists():
            own = BUILD / f"scene{i + 1}.aiff"
            subprocess.run(["say", "-v", VOICE, "-r", str(RATE), "-o", str(own), spoken(caption)], check=True)
        hold = PAUSE + (END_HOLD if i == len(SCENES) - 1 else 0)   # time to read the take-aways
        parts.append((slide(i, title, caption), own, duration(own) + hold))
    total = sum(p[2] for p in parts)
    print("scene lengths:", [round(p[2], 1) for p in parts], "| total", round(total, 1), "s")
    if slides_only:
        return

    import imageio_ffmpeg
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    clips = []
    for k, (png, aiff, dur) in enumerate(parts):
        clip = BUILD / f"clip{k + 1}.mp4"
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-loop", "1", "-framerate", "25", "-i", str(png),
                        "-i", str(aiff), "-af", f"apad=whole_dur={dur}", "-t", f"{dur}",
                        "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-r", "25",
                        "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", str(clip)], check=True)
        clips.append(clip)
    listing = BUILD / "clips.txt"
    listing.write_text("".join(f"file '{c}'\n" for c in clips))
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
                    "-c", "copy", "-movflags", "+faststart", str(OUT)], check=True)
    print("video:", OUT)


if __name__ == "__main__":
    main(slides_only="--slides" in sys.argv, use_tts="--tts" in sys.argv)
