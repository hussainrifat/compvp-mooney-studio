"""Mooney Studio: Gradio GUI for the Mooney tool.  Run:  python app.py  ->  http://127.0.0.1:7860

Processing comes unchanged from mooney.py (make_mooney / find_threshold / white_fraction);
look and feel lives in ui_style.py. This file only wires the two together.
"""
from __future__ import annotations

import tempfile
import time
import zipfile
from pathlib import Path

import gradio as gr
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

from cli import EXTS, list_images
from mooney import find_threshold, make_mooney, prepare, white_fraction
import ui_style as ui

# ---------------------------------------------------------------- parameters (unchanged ranges/defaults)
BLUR_DEFAULT, WHITE_DEFAULT, SIZE_DEFAULT, INVERT_DEFAULT = 4.0, 40.0, 0, False
SIZES = [0, 250, 256, 384, 512]
SIZE_CHOICES = [("Original size (no resize)", 0)] + [(f"{s} px (longer side)", s) for s in SIZES[1:]]
EXAMPLES = [str(p) for p in sorted(Path("../data/selected").glob("face_00[2468].png"))]
OUT_DIR = Path(tempfile.mkdtemp(prefix="mooney_studio_"))   # downloads are written here


# ---------------------------------------------------------------- single image
def computed_threshold(img: Image.Image, blur: float, white: float, size: int) -> float:
    """Report-only: the threshold make_mooney uses, recomputed with the same helpers."""
    gray = np.asarray(prepare(img, size).convert("L"), dtype=np.float64)
    blurred = gaussian_filter(gray, sigma=blur) if blur > 0 else gray
    return find_threshold(blurred, white)


def process_single(path, blur, white, size, invert):
    """Returns: mooney image, compare pair, meta line, details card, export button."""
    no_export = gr.update(value=None, visible=False)
    if not path:
        return None, None, ui.meta_html(), ui.details_html("empty"), no_export
    try:
        src = Image.open(path)
        w0, h0 = src.size
        t0 = time.perf_counter()
        original, moon = make_mooney(src, blur, white, int(size), invert)
        ms = 1000 * (time.perf_counter() - t0)
        actual = 100 * white_fraction(np.asarray(moon))
        thr = computed_threshold(src, blur, white, int(size))
    except Exception as e:  # unreadable file etc.
        gr.Warning(f"Could not process this image: {e}")
        return None, None, ui.meta_html(), ui.details_html("error", message=f"Could not process this image: {e}"), no_export

    stem = Path(path).stem
    out_path = OUT_DIR / f"{stem}_mooney.png"
    moon.save(out_path)
    meta = ui.meta_html(
        f"<b>{Path(path).name}</b> · {w0} × {h0} px",
        f"<b>Mooney</b> · {moon.width} × {moon.height} px · {actual:.2f} % white",
    )
    metrics = [
        ("Input size", f"{w0} × {h0} px"),
        ("Output size", f"{moon.width} × {moon.height} px"),
        ("Gaussian σ", f"{blur:g} px"),
        ("Target white", f"{white:g} %"),
        ("Achieved white", f"{actual:.2f} %"),
        ("Threshold", f"{thr:.2f} / 255"),
        ("Processing time", f"{ms:.0f} ms"),
    ]
    return (moon, (original.convert("L"), moon), meta, ui.details_html("ok", metrics),
            gr.update(value=str(out_path), visible=True))


def reset_controls():
    return BLUR_DEFAULT, WHITE_DEFAULT, SIZE_DEFAULT, INVERT_DEFAULT


# ---------------------------------------------------------------- batch
def process_batch(files, src, project, blur, white, size, invert, progress=gr.Progress()):
    """Same per-image processing as the CLI: writes <project>/Original and <project>/Mooney."""
    hide = gr.update(value=None, visible=False)
    if files:
        paths = sorted((Path(f) for f in files if Path(f).suffix.lower() in EXTS), key=lambda p: p.name)
        source = f"{len(paths)} uploaded file(s)"
    else:
        folder = Path(src or "").expanduser()
        if not folder.is_dir():
            return ui.batch_status_html("error", message=f"Source folder not found: {folder}"), None, hide
        paths, source = list_images(folder), str(folder)
    if not paths:
        return ui.batch_status_html("error", message="No supported images found (png, jpg, pgm, bmp, tif, webp)."), None, hide

    proj = Path(project or "../batch_output").expanduser()
    (proj / "Original").mkdir(parents=True, exist_ok=True)
    (proj / "Mooney").mkdir(parents=True, exist_ok=True)
    gallery, whites = [], []
    t0 = time.perf_counter()
    for p in progress.tqdm(paths, desc="Processing"):
        orig, moon = make_mooney(Image.open(p), blur, white, int(size), invert)
        orig.save(proj / "Original" / f"{p.stem}.png")
        moon.save(proj / "Mooney" / f"{p.stem}.png")
        whites.append(100 * white_fraction(np.asarray(moon)))
        gallery.append((moon, p.stem))
    secs = time.perf_counter() - t0

    zip_path = OUT_DIR / f"mooney_batch_{time.strftime('%Y%m%d_%H%M%S')}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for p in paths:
            z.write(proj / "Mooney" / f"{p.stem}.png", f"Mooney/{p.stem}.png")
    metrics = [
        ("Images processed", str(len(paths))),
        ("Source", source if len(source) < 28 else "…" + source[-26:]),
        ("Written to", str(proj) if len(str(proj)) < 28 else "…" + str(proj)[-26:]),
        ("Achieved white", f"{min(whites):.2f}–{max(whites):.2f} %"),
        ("Total time", f"{secs:.1f} s"),
    ]
    return ui.batch_status_html("ok", metrics), gallery, gr.update(value=str(zip_path), visible=True)


# ---------------------------------------------------------------- layout
with gr.Blocks(title="Mooney Studio", theme=ui.THEME, css=ui.CSS, js=ui.FORCE_LIGHT, fill_width=True) as demo:  # gradio<6
    # header
    with gr.Row(elem_id="ms-header", equal_height=True):
        gr.HTML(ui.brand_html(), elem_classes="ms-html")
        export_btn = gr.DownloadButton("Export result", variant="primary", size="sm", visible=False,
                                       elem_id="ms-export", scale=0, min_width=140)

    with gr.Row(equal_height=False):
        # left sidebar: processing controls
        with gr.Column(scale=0, min_width=300, elem_id="ms-sidebar"):
            gr.HTML(ui.sidebar_title_html(), elem_classes="ms-html")
            gr.HTML(ui.section_html("Gaussian blur", first=True), elem_classes="ms-html")
            blur = gr.Slider(0, 20, value=BLUR_DEFAULT, step=0.5, label="Blur strength σ (px)",
                             info="Gaussian σ in pixels; higher = smoother shapes")
            gr.HTML(ui.section_html("White pixel target"), elem_classes="ms-html")
            white = gr.Slider(1, 60, value=WHITE_DEFAULT, step=0.5, label="White pixels (%)",
                              info="Binary search finds the exact threshold")
            gr.HTML(ui.section_html("Image size"), elem_classes="ms-html")
            size = gr.Dropdown(SIZE_CHOICES, value=SIZE_DEFAULT, label="Resize",
                               info="Original size keeps the input resolution")
            gr.HTML(ui.section_html("Options"), elem_classes="ms-html")
            invert = gr.Checkbox(INVERT_DEFAULT, label="Invert output (black ↔ white)")
            reset = gr.Button("Reset to defaults", size="sm", variant="secondary", elem_id="ms-reset")

        # main workspace
        with gr.Column(scale=1, min_width=360):
            with gr.Tabs(elem_id="ms-modes"):
                with gr.Tab("Single image"):
                    with gr.Row(equal_height=True):
                        inp = gr.Image(label="Original", type="filepath", sources=["upload", "clipboard"],
                                       height=420, elem_classes="ms-panel",
                                       placeholder="Drop an image here or click to browse\nPNG · JPG · BMP · TIFF · WebP")
                        out = gr.Image(label="Mooney result", type="pil", format="png", height=420, interactive=False,
                                       show_download_button=True, show_fullscreen_button=True, elem_classes="ms-panel")
                    meta = gr.HTML(ui.meta_html(), elem_classes="ms-html")
                    with gr.Accordion("Before / after comparison", open=False):
                        compare = gr.ImageSlider(type="pil", format="png", height=420, show_label=False, interactive=False)
                    details = gr.HTML(ui.details_html("empty"), elem_classes="ms-html")
                    if EXAMPLES:
                        with gr.Column(elem_id="ms-examples"):
                            gr.Examples(EXAMPLES, inputs=inp, label="Example faces · Extended Yale B")

                with gr.Tab("Batch"):
                    with gr.Row(equal_height=False):
                        batch_files = gr.File(label="Images to process", file_count="multiple",
                                              file_types=sorted(EXTS), height=180)
                        with gr.Column():
                            batch_src = gr.Textbox(label="…or a source folder", value="../data/selected",
                                                   info="Used when no files are added on the left.")
                            batch_proj = gr.Textbox(label="Output folder", value="../batch_output",
                                                    info="Writes Original/ and Mooney/ inside this folder.")
                    with gr.Row():
                        run = gr.Button("Process batch", variant="primary")
                        zip_btn = gr.DownloadButton("Download all (ZIP)", variant="secondary", visible=False)
                    batch_status = gr.HTML(ui.batch_status_html("empty"), elem_classes="ms-html")
                    gallery = gr.Gallery(label="Mooney results", columns=8, height=460, object_fit="contain", format="png",
                                         show_download_button=True, preview=False)

    # events: any control change re-processes the current image
    single_io = dict(fn=process_single, inputs=[inp, blur, white, size, invert],
                     outputs=[out, compare, meta, details, export_btn])
    for c in (inp, blur, white, size, invert):
        c.change(**single_io)
    reset.click(reset_controls, outputs=[blur, white, size, invert])
    run.click(process_batch, [batch_files, batch_src, batch_proj, blur, white, size, invert],
              [batch_status, gallery, zip_btn])

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860, allowed_paths=["../data", str(OUT_DIR)],
                favicon_path=str(ui.LOGO) if ui.LOGO.exists() else None)
