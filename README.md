<p align="center">
  <img src="assets/logo_full.png" alt="Mooney Image Tool" width="300">
</p>

<h1 align="center">Mooney Studio</h1>

<p align="center">
  Generate Mooney images with an exact share of white pixels, and test how modern vision systems perceive them.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.12-0B1F4A">
  <img alt="Gradio" src="https://img.shields.io/badge/GUI-Gradio%205-155EEF">
  <img alt="PyTorch MPS" src="https://img.shields.io/badge/PyTorch-MPS%20%7C%20CPU-155EEF">
  <img alt="Ollama" src="https://img.shields.io/badge/VLM-Ollama-0B1F4A">
</p>

---

## Overview

Mooney images are two-tone pictures of faces or objects under strong light. Humans can still see a face and even its
3D shape in them; this project asks **how well state-of-the-art computer vision systems do the same**.

The repository contains the complete pipeline for Parts 1 and 2 of the *Computational Visual Perception* project
(FAU Erlangen-Nürnberg):

1. **Data**: 100 faces from the Extended Yale Face Database B, selected with a reproducible, stratified rule
   (all 38 subjects, light from the left/right in equal numbers, mild / medium / strong side light).
2. **Mooney generation**: a CLI and a GUI that turn any image into a Mooney image with full control over blur strength
   and the percentage of white pixels, including batch processing.
3. **Vision systems**: every original and every Mooney image is processed by
   - **Depth Anything V2 Small**: monocular depth estimation
   - **Qwen2.5-VL 7B**: a vision-language model asked inverse-rendering questions
     (is there a face, where does the light come from, how is the head turned?)
4. **Analysis**: original vs. Mooney results, scored against the ground-truth light direction encoded in the Yale B file names.

## How a Mooney image is made

```
image ──► grayscale ──► Gaussian blur (σ) ──► threshold t ──► binary image (0 / 255)
                                                   ▲
                    binary search on t until exactly N % of the pixels are white
```

Instead of hand-tuning a threshold per image, the threshold is found by **binary search**: raising `t` makes fewer
pixels white, so the white fraction is monotone in `t` and the search converges to the requested percentage
(e.g. 40.00 % for every image). This follows the procedure described by Egger et al. (see [References](#references)).

Settings used for the submission: **σ = 4 px, 40 % white, native resolution (168 × 192)**. The original paper used
16 % white on renders with a black background; the Yale B crops contain only the face, where 16 % leaves just a few
highlights, so the share was raised to keep a comparable visual density on the face.

## Mooney Studio (GUI)

A Gradio workspace with a processing sidebar and side-by-side previews.

- Blur strength and white-pixel target with synchronized sliders and number inputs; resize and invert options
- Original and Mooney result side by side, plus a before/after comparison slider
- Processing details computed for every image: input/output size, σ, target and achieved white share,
  threshold, processing time
- Export of the result as lossless PNG
- Batch mode: upload files or point to a folder, preview all results, download them as a ZIP
- Responsive layout for desktop, tablet and phone; always rendered in the light theme

```bash
cd mooney_tool
python app.py            # opens http://127.0.0.1:7860
```

## Repository structure

```
├── mooney_tool/
│   ├── mooney.py          # core: prepare(), find_threshold(), make_mooney(), white_fraction()
│   ├── cli.py             # generate / sheet / subset commands
│   ├── app.py             # Mooney Studio GUI (Gradio)
│   └── ui_style.py        # GUI design system (theme, CSS, HTML snippets)
├── select_dataset.py      # stratified selection of 100 Yale B images + metadata.csv
├── run_depth.py           # vision system 1: Depth Anything V2 Small
├── run_vlm.py             # vision system 2: Qwen2.5-VL 7B via Ollama
├── analyze.py             # original-vs-Mooney analysis and figures
├── check_submission.py    # verifies folder structure, builds the zip and its md5
├── slides/build_deck.js   # builds the result slides (pptxgenjs)
├── part2/                 # Part 2: flyvis simulations, figures, summary video, submission build
├── assets/                # logo
└── requirements.txt
```

## Installation

Tested on macOS (Apple Silicon, PyTorch MPS). On other platforms the depth model falls back to the CPU.

```bash
git clone https://github.com/hussainrifat/compvp-mooney-studio.git
cd compvp-mooney-studio
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

The vision-language model runs locally through [Ollama](https://ollama.com):

```bash
ollama pull qwen2.5vl:7b
```

Depth Anything V2 Small is downloaded automatically from Hugging Face on first use.

## Usage

All commands are run from the repository root unless stated otherwise.

**1. Dataset.** Download the *Extended Yale Face Database B (cropped)* yourself (it is not included in this
repository) and extract it to `data/raw/CroppedYale/`. Then select the 100 images:

```bash
python select_dataset.py            # -> data/selected/face_001.png … face_100.png, data/metadata.csv
```

**2. Mooney images.**

```bash
python mooney_tool/cli.py generate data/selected project --blur 4 --white 40 --size 0
python mooney_tool/cli.py sheet project/Mooney sheet.jpg --cols 10     # contact sheet for manual selection
python mooney_tool/cli.py subset project face_005 face_013 …           # copy the chosen top 10
```

**3. Vision systems.** Both scripts process `project/Original` and `project/Mooney` and skip finished files.

```bash
python run_depth.py                 # -> project/Result1/{Original,Mooney}/*.png
python run_vlm.py                   # -> project/Result2/{Original,Mooney}/*.json
```

**4. Analysis and submission.**

```bash
python analyze.py                   # -> analysis/*.csv, figures/*.png
python check_submission.py --pptx slides.pptx --zip submission.zip
```

## Key findings

| | Original | Mooney |
|---|---|---|
| Depth: correlation with the original depth map | — | r = −0.09 (chance level: −0.07) |
| Depth: how strongly depth follows pixel brightness, \|r\| | 0.13 | 0.72 |
| VLM: face detected | 100 % | 66 % |
| VLM: light direction (left/right) correct | 50 % | 19 % |
| VLM: head pose correctly reported as frontal | 96 % | 16 % |

- On Mooney images the depth model no longer recovers the face: its depth map is no closer to the true shape than
  that of a different face, and it largely follows the black/white regions instead.
- The VLM recognises fewer faces in Mooney images and often reads the light/shadow boundary as a turned head.
  When it does name a light direction on a Mooney image, it is right in 19 of 21 cases.

## Part 2: Mooney faces in a simulated fly visual system

The ten selected faces (original and Mooney) are fed into [flyvis](https://github.com/TuragaLab/flyvis), a
connectome-constrained model of the fly visual system (45,669 neurons, 64 cell types, 721 hexagonal columns),
using the best pretrained network of ensemble `flow/0000`. The code and its own environment (Python 3.11) are in `part2/`.

| Condition | Presentation | Measured |
|---|---|---|
| SteadyState | 2 s fade-in, image for 1 s | end of the 1 s (settled) |
| MooneyFirst | Mooney 1 s, then original 1 s | 70 ms after the switch |
| RGBFirst | original 1 s, then Mooney 1 s | 70 ms after the switch |

The timing comes from `timing_test.py`. The whole network settles to within 1 % after about 0.5 s, and after a switch
T5 and the medulla peak at about 70 ms.

```bash
cd part2
python3.11 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python prepare_stimuli.py     # images -> 721 hexagonal photoreceptor columns (BoxEye)
python timing_test.py         # settling time and switch transients
python run_conditions.py      # SteadyState, MooneyFirst, RGBFirst for all 10 faces
python plot_results.py        # whole-network figures (as Fig. 1g of the paper) -> Results/<condition>/
python summary_figures.py     # comparison figures -> Results/Summary/
python ensemble_check.py      # robustness check with the 10 best models
```

Findings:

- **SteadyState:** original and Mooney give similar activity maps. The mean correlation across columns is about 0.89
  in every region and 0.83 in T4/T5. The network follows local brightness; nothing in it is specific to faces.
- **The order effect is short-lived and asymmetric.** 70 ms after switching from a Mooney to the original, a "ghost"
  of the Mooney remains in Mi1, Tm3, Tm9, C2 and T4/T5: similarity to the original's steady state is 0.70–0.75 in the
  medulla and T4/T5. The switch from original to Mooney leaves almost no trace (0.91–0.97), because the Mooney is a
  thresholded version of the original.
- **Robust across models:** `ensemble_check.py` repeats the analysis with the 10 best models of the ensemble. The
  asymmetric order effect holds in all 10. Only model 000 becomes fully stationary within 1 s; the others keep
  changing slowly, so the exact timing is model-specific.
- **No lasting memory (best model):** after 0.2–0.3 s the first image has no effect. Humans, in contrast, keep a lasting
  recognition benefit when they see the original before its Mooney.

## Data and models

| Component | Source | Licence |
|---|---|---|
| Extended Yale Face Database B (cropped) | Georghiades et al.; Lee et al. | research use; **not redistributed here** |
| Depth Anything V2 Small | `depth-anything/Depth-Anything-V2-Small-hf` | Apache-2.0 |
| Qwen2.5-VL 7B Instruct | `qwen2.5vl:7b` (Ollama) | Apache-2.0 |
| flyvis 1.2.0 (pretrained models) | `TuragaLab/flyvis` | MIT |

No face images are stored in this repository.

## References

- B. Egger, M. Siegel, R. Arora, A. A. Soltani, I. Yildirim, J. Tenenbaum. *Inverse Rendering Best Explains Face
  Perception Under Extreme Illuminations.*
- A. S. Georghiades, P. N. Belhumeur, D. J. Kriegman. *From Few to Many: Illumination Cone Models for Face Recognition
  under Variable Lighting and Pose.* IEEE TPAMI, 2001.
- K.-C. Lee, J. Ho, D. J. Kriegman. *Acquiring Linear Subspaces for Face Recognition under Variable Lighting.*
  IEEE TPAMI, 2005.
- J. K. Lappalainen et al. *Connectome-constrained networks predict neural activity across the fly visual system.*
  Nature, 2024.
- L. Yang et al. *Depth Anything V2.* 2024.
- Qwen Team. *Qwen2.5-VL Technical Report.* 2025.
