"""Vision system 2: vision-language model (Qwen2.5-VL 7B via Ollama).

The same prompt is asked for every image (original and Mooney), answers are JSON.
Reads   project/Original/*.png and project/Mooney/*.png
Writes  project/Result2/{Original,Mooney}/<stem>.json

Usage:  python run_vlm.py [--project project] [--model qwen2.5vl:7b] [--force] [--limit N]
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import ollama
from tqdm import tqdm

KINDS = ("Original", "Mooney")

# Inverse-rendering style questions: is there a face, where does the light come from,
# how is the head oriented. Directions are always from the viewer's perspective,
# matching the ground truth in data/metadata.csv (light_from_image).
PROMPT = """This image may or may not show a human face. Answer in JSON with exactly these keys:
"contains_face": true or false,
"confidence": a number from 0 to 1 for how sure you are about contains_face,
"description": one short sentence describing what you see,
"light_horizontal": where the main light comes from horizontally, from the viewer's perspective, one of ["left","right","front","unknown"],
"light_vertical": where the main light comes from vertically, one of ["above","level","below","unknown"],
"head_pose": the head orientation from the viewer's perspective, one of ["frontal","turned_left","turned_right","unknown"]
Answer only with JSON."""

KEYS = ["contains_face", "confidence", "description", "light_horizontal",
        "light_vertical", "head_pose"]


def ask(model: str, image: Path) -> str:
    r = ollama.chat(
        model=model,
        messages=[{"role": "user", "content": PROMPT, "images": [str(image)]}],
        format="json",
        options={"temperature": 0, "seed": 0},
    )
    return r["message"]["content"]


def parse(text: str) -> dict | None:
    try:
        d = json.loads(text)
    except json.JSONDecodeError:
        return None
    return d if isinstance(d, dict) and all(k in d for k in KEYS) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="project")
    ap.add_argument("--model", default="qwen2.5vl:7b")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--limit", type=int, default=0, help="only first N images per folder (testing)")
    a = ap.parse_args()

    proj = Path(a.project)
    for kind in KINDS:
        dst = proj / "Result2" / kind
        dst.mkdir(parents=True, exist_ok=True)
        files = sorted((proj / kind).glob("*.png"))
        if a.limit:
            files = files[: a.limit]
        todo = [p for p in files if a.force or not (dst / f"{p.stem}.json").exists()]
        print(f"{kind}: {len(files)} images, {len(files) - len(todo)} already done")
        for p in tqdm(todo, desc=f"VLM {kind}"):
            t0 = time.time()
            raw = ask(a.model, p)
            ans, retried = parse(raw), False
            if ans is None:                      # one retry, then keep raw text and flag it
                raw, retried = ask(a.model, p), True
                ans = parse(raw)
            record = {
                "image": f"{kind}/{p.name}",
                "model": a.model,
                "prompt": PROMPT,
                "answer": ans,
                "valid_json": ans is not None,
                "retried": retried,
                "raw_response": None if ans is not None else raw,
                "seconds": round(time.time() - t0, 2),
            }
            (dst / f"{p.stem}.json").write_text(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
