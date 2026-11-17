"""Presentation layer for the Mooney Studio GUI: colours, theme, CSS and small HTML snippets.

Nothing here touches image processing; app.py wires these pieces to mooney.py.
"""
from __future__ import annotations

import base64
import html
from pathlib import Path

import gradio as gr

# ---------------------------------------------------------------- design tokens
NAVY = "#0B1F4A"        # primary navy
BLUE = "#155EEF"        # interactive blue
BLUE_HOVER = "#1149C4"
BLUE_SOFT = "#EEF4FF"
BG = "#F6F8FC"          # page background
CARD = "#FFFFFF"        # cards
BORDER = "#E2E8F0"
TEXT = "#101828"        # primary text
MUTED = "#667085"       # secondary text
SUCCESS = "#12B76A"
ERROR = "#D92D20"

LOGO = Path(__file__).resolve().parent.parent / "assets" / "logo_mark.png"


def _logo_data_uri() -> str:
    if not LOGO.exists():
        return ""
    return "data:image/png;base64," + base64.b64encode(LOGO.read_bytes()).decode()


# ---------------------------------------------------------------- Gradio theme
THEME = gr.themes.Base(
    primary_hue=gr.themes.colors.blue,
    neutral_hue=gr.themes.colors.slate,
    font=[gr.themes.GoogleFont("Inter"), "ui-sans-serif", "system-ui", "Helvetica", "Arial", "sans-serif"],
    font_mono=[gr.themes.GoogleFont("JetBrains Mono"), "ui-monospace", "Menlo", "monospace"],
    radius_size=gr.themes.sizes.radius_md,
).set(
    body_background_fill=BG,
    body_text_color=TEXT,
    body_text_color_subdued=MUTED,
    background_fill_primary=CARD,
    background_fill_secondary=BG,
    border_color_primary=BORDER,
    block_background_fill=CARD,
    block_border_color=BORDER,
    block_border_width="1px",
    block_radius="12px",
    block_shadow="0 1px 2px rgba(16, 24, 40, 0.04)",
    block_label_background_fill=CARD,
    block_label_border_color=BORDER,
    block_label_text_color="#344054",
    block_title_text_color=TEXT,
    block_title_text_weight="600",
    block_info_text_color=MUTED,
    input_background_fill=CARD,
    input_border_color="#D0D5DD",
    input_border_color_focus=BLUE,
    input_shadow_focus="0 0 0 3px rgba(21, 94, 239, 0.15)",
    button_primary_background_fill=BLUE,
    button_primary_background_fill_hover=BLUE_HOVER,
    button_primary_text_color="#FFFFFF",
    button_primary_border_color=BLUE,
    button_secondary_background_fill=CARD,
    button_secondary_background_fill_hover="#F9FAFB",
    button_secondary_border_color="#D0D5DD",
    button_secondary_text_color="#344054",
    slider_color=BLUE,
    checkbox_background_color_selected=BLUE,
    checkbox_border_color_selected=BLUE,
    color_accent=BLUE,
    color_accent_soft=BLUE_SOFT,
    loader_color=BLUE,
)

# ---------------------------------------------------------------- CSS (scoped to ms-* ids/classes)
CSS = f"""
.gradio-container {{ max-width: 1440px !important; margin: 0 auto !important; padding: 16px 24px 32px !important; }}
footer {{ display: none !important; }}

/* header */
#ms-header {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 12px; padding: 8px 14px;
  align-items: center; box-shadow: 0 1px 2px rgba(16,24,40,.04); margin-bottom: 4px; min-height: 0; }}
#ms-header > .block {{ border: none !important; box-shadow: none !important; background: transparent !important; padding: 0 !important; }}

/* plain HTML blocks: no extra frame or padding */
.ms-html, .ms-html .html-container {{ padding: 0 !important; border: none !important; background: transparent !important; box-shadow: none !important; }}
.ms-brand {{ display: flex; align-items: center; gap: 12px; }}
.ms-brand img {{ height: 36px; width: auto; }}
.ms-brand .name {{ font-size: 17px; font-weight: 700; color: {NAVY}; letter-spacing: -0.2px; line-height: 1.2; }}
.ms-brand .sub {{ font-size: 12.5px; color: {MUTED}; line-height: 1.2; }}
#ms-export {{ max-width: 170px; margin-left: auto; padding: 7px 14px !important; border-radius: 8px !important; font-weight: 600; }}

/* sidebar */
#ms-sidebar {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 12px; padding: 18px 16px;
  gap: 6px; box-shadow: 0 1px 2px rgba(16,24,40,.04); align-self: flex-start; position: sticky; top: 12px; }}
#ms-sidebar .form {{ border: none !important; box-shadow: none !important; background: transparent !important; gap: 0 !important; }}
#ms-sidebar .block {{ border: none !important; box-shadow: none !important; background: transparent !important;
  padding: 6px 0 !important; }}
#ms-sidebar .html-container {{ padding: 0 !important; }}
.ms-panel-title {{ font-size: 15px; font-weight: 700; color: {TEXT}; margin: 0 0 2px; }}
.ms-panel-sub {{ font-size: 12.5px; color: {MUTED}; margin: 0 0 6px; }}
.ms-section {{ font-size: 11px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; color: {MUTED};
  padding-top: 12px; margin-top: 4px; border-top: 1px solid {BORDER}; }}
.ms-section.first {{ border-top: none; padding-top: 4px; }}
#ms-reset {{ margin-top: 10px; border: 1px solid #D0D5DD !important; background: {CARD} !important; color: #344054 !important;
  border-radius: 8px !important; box-shadow: 0 1px 2px rgba(16,24,40,.05); }}
#ms-reset:hover {{ background: #F9FAFB !important; border-color: #98A2B3 !important; }}

/* segmented mode switch */
#ms-modes > .tab-wrapper, #ms-modes .tab-container {{ border-bottom: none !important; }}
#ms-modes .tab-container {{ background: #EEF1F6; border-radius: 10px; padding: 3px; width: fit-content; gap: 2px; }}
#ms-modes button[role="tab"] {{ border: none !important; border-radius: 8px !important; padding: 6px 16px !important;
  font-weight: 600; color: {MUTED}; background: transparent; transition: background .15s, color .15s; }}
#ms-modes button[role="tab"].selected, #ms-modes button[role="tab"][aria-selected="true"] {{ background: {CARD} !important;
  color: {NAVY} !important; box-shadow: 0 1px 2px rgba(16,24,40,.08); }}
#ms-modes button[role="tab"]::after {{ display: none !important; }}
#ms-modes button[role="tab"]:focus-visible {{ outline: 2px solid {BLUE}; outline-offset: 1px; }}

/* image panels */
.ms-panel {{ border-radius: 12px !important; }}
.ms-panel img {{ object-fit: contain !important; }}
.ms-meta {{ display: flex; justify-content: space-between; gap: 12px; font-size: 12.5px; color: {MUTED}; padding: 2px 4px 0; }}
.ms-meta b {{ color: {TEXT}; font-weight: 600; }}
.ms-meta .col {{ flex: 1 1 0; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}

/* details card */
.ms-card {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 12px; padding: 14px 16px; }}
.ms-card-head {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }}
.ms-card-title {{ font-size: 13px; font-weight: 600; color: {TEXT}; }}
.ms-pill {{ display: inline-flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 600; padding: 3px 10px;
  border-radius: 999px; background: #F2F4F7; color: {MUTED}; }}
.ms-pill::before {{ content: ""; width: 7px; height: 7px; border-radius: 50%; background: currentColor; }}
.ms-pill.ok {{ background: #ECFDF3; color: #027A48; }}
.ms-pill.err {{ background: #FEF3F2; color: {ERROR}; }}
.ms-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(118px, 1fr)); gap: 8px; }}
.ms-metric {{ background: {BG}; border: 1px solid #EDF1F7; border-radius: 10px; padding: 9px 11px; }}
.ms-metric .k {{ font-size: 11.5px; color: {MUTED}; }}
.ms-metric .v {{ font-size: 15px; font-weight: 600; color: {TEXT}; font-variant-numeric: tabular-nums; margin-top: 2px;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.ms-empty {{ font-size: 13px; color: {MUTED}; }}
.ms-error {{ font-size: 13px; color: {ERROR}; }}

/* example gallery */
#ms-examples .gallery {{ gap: 10px !important; }}
#ms-examples .gallery-item, #ms-examples button.gallery-item {{ border-radius: 10px !important; border: 1px solid {BORDER} !important;
  transition: border-color .15s, box-shadow .15s; }}
#ms-examples .gallery-item:hover {{ border-color: {BLUE} !important; }}
#ms-examples .gallery-item.selected, #ms-examples .gallery-item[aria-selected="true"] {{ border-color: {BLUE} !important;
  box-shadow: 0 0 0 3px rgba(21,94,239,.18) !important; }}

/* secondary buttons: visible outline on the light page */
button.secondary {{ border: 1px solid #D0D5DD !important; box-shadow: 0 1px 2px rgba(16,24,40,.05); }}
button.secondary:hover {{ border-color: #98A2B3 !important; }}

/* accessibility: visible keyboard focus everywhere */
button:focus-visible, input:focus-visible, select:focus-visible {{ outline: 2px solid {BLUE} !important; outline-offset: 2px; }}

/* responsive */
@media (max-width: 1024px) {{
  #ms-sidebar {{ position: static; }}
}}
@media (max-width: 900px) {{
  #ms-sidebar {{ order: 2; flex: 1 1 100% !important; min-width: 100% !important; }}  /* full-width controls below the images */
}}
@media (max-width: 720px) {{
  .gradio-container {{ padding: 10px 10px 24px !important; }}
  .ms-brand .sub {{ display: none; }}
  .ms-meta {{ flex-direction: column; gap: 2px; }}
  #ms-sidebar {{ order: 2; }}   /* images and upload first on phones, controls below */
  #ms-export {{ max-width: 140px; }}
}}
"""

# Always render the light theme, even when the OS is in dark mode.
FORCE_LIGHT = """() => {
  const url = new URL(window.location);
  if (url.searchParams.get('__theme') !== 'light') {
    url.searchParams.set('__theme', 'light');
    window.location.href = url.href;
  }
}"""


# ---------------------------------------------------------------- HTML snippets
def brand_html() -> str:
    src = _logo_data_uri()
    img = f'<img src="{src}" alt="Mooney Image Tool logo">' if src else ""
    return (f'<div class="ms-brand">{img}<div><div class="name">Mooney Studio</div>'
            f'<div class="sub">Image Processing Workspace</div></div></div>')


def sidebar_title_html() -> str:
    return ('<div class="ms-panel-title">Processing controls</div>'
            '<div class="ms-panel-sub">Grayscale → Gaussian blur → exact-share threshold</div>')


def section_html(title: str, first: bool = False) -> str:
    return f'<div class="ms-section{" first" if first else ""}">{html.escape(title)}</div>'


def meta_html(left: str = "", right: str = "") -> str:
    return f'<div class="ms-meta"><div class="col">{left}</div><div class="col">{right}</div></div>'


def details_html(state: str, metrics: list[tuple[str, str]] | None = None, message: str = "") -> str:
    """state: 'empty' | 'ok' | 'error'. metrics: (label, value) pairs that were actually computed."""
    pill = {"empty": ('<span class="ms-pill">Waiting for image</span>'),
            "ok": ('<span class="ms-pill ok">Processed</span>'),
            "error": ('<span class="ms-pill err">Error</span>')}[state]
    head = f'<div class="ms-card-head"><div class="ms-card-title">Processing details</div>{pill}</div>'
    if state == "ok" and metrics:
        tiles = "".join(f'<div class="ms-metric"><div class="k">{html.escape(k)}</div>'
                        f'<div class="v">{html.escape(v)}</div></div>' for k, v in metrics)
        body = f'<div class="ms-grid">{tiles}</div>'
    elif state == "error":
        body = f'<div class="ms-error">{html.escape(message)}</div>'
    else:
        body = ('<div class="ms-empty">Upload an image or choose an example face below. '
                'Image sizes, the computed threshold and the achieved share of white pixels appear here.</div>')
    return f'<div class="ms-card">{head}{body}</div>'


def batch_status_html(state: str, metrics: list[tuple[str, str]] | None = None, message: str = "") -> str:
    head_map = {"empty": '<span class="ms-pill">Not started</span>', "ok": '<span class="ms-pill ok">Completed</span>',
                "error": '<span class="ms-pill err">Error</span>'}
    head = f'<div class="ms-card-head"><div class="ms-card-title">Batch status</div>{head_map[state]}</div>'
    if state == "ok" and metrics:
        tiles = "".join(f'<div class="ms-metric"><div class="k">{html.escape(k)}</div>'
                        f'<div class="v">{html.escape(v)}</div></div>' for k, v in metrics)
        body = f'<div class="ms-grid">{tiles}</div>'
    elif state == "error":
        body = f'<div class="ms-error">{html.escape(message)}</div>'
    else:
        body = ('<div class="ms-empty">Add images (or give a source folder) and press <b>Process batch</b>. '
                'The current sidebar settings are used for every image.</div>')
    return f'<div class="ms-card">{head}{body}</div>'
