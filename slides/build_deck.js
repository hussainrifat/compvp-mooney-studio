// Builds slides/CompVP_Part1_Rifat.pptx (11 slides, PowerPoint 16:9 wide).
// Numbers come from slides/deck_numbers.json (written from analysis/ by Python).
// Run from the project root:  NODE_PATH=<dir with pptxgenjs> node slides/build_deck.js
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.APPLY_THEME);

const ROOT = path.resolve(__dirname, "..");
const P = (...p) => path.join(ROOT, ...p);
const N = JSON.parse(fs.readFileSync(P("slides", "deck_numbers.json"), "utf8"));
const OUT = P("slides", "CompVP_Part1_Rifat.pptx");

// ---------------------------------------------------------------- theme
// Colours taken from the project logo (assets/logo_full.png):
// navy wordmark, royal-blue moon, cyan highlight; white base, light blue tint for cards.
const THEME = {
  name: "Mooney Image Tool",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "0E1A3A",       // body text (near-black navy)
    lt1: "FFFFFF",
    dk2: "021E69",       // logo navy: titles, Mooney series
    lt2: "EEF4FD",       // card tint
    accent1: "005ADB",   // logo royal blue: Original series, key numbers
    accent2: "03BAFC",   // logo cyan: badges, highlights
    accent3: "5E6E8F",   // muted slate: captions, footer
    accent4: "36CDFE", accent5: "0047B3", accent6: "9FB3D9",
    hlink: "005ADB", folHlink: "5E6E8F",
  },
};
const HEX = THEME.colors;
const ORIG = HEX.accent1, MOON = HEX.dk2;
const LOGO_MARK = P("assets", "logo_mark.png"), LOGO_FULL = P("assets", "logo_full.png");

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.author = "Jakir Hussain Rifat";
pres.title = "CompVP Project Part 1 - Mooney Faces";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const W = 13.333;

// ---------------------------------------------------------------- layouts
pres.defineSlideMaster({
  title: "TITLE_LIGHT",
  background: { color: C.background1 },
  objects: [
    { image: { path: LOGO_MARK, x: 0.7, y: 0.75, w: 1.16, h: 1.0 } },
    { placeholder: { options: { name: "title", type: "title", x: 0.7, y: 2.0, w: 6.3, h: 1.75,
        fontSize: 42, bold: true, color: C.text2, valign: "bottom", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.7, y: 3.95, w: 6.3, h: 1.0,
        fontSize: 18, color: C.accent1, valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 11.4, h: 0.8,
        fontSize: 30, bold: true, color: C.text2, valign: "middle", margin: 0 }, text: "" } },
    { image: { path: LOGO_MARK, x: 12.12, y: 0.42, w: 0.6, h: 0.52 } },
    { text: { text: "Jakir Hussain Rifat  ·  CompVP Project Part 1",
        options: { x: 0.6, y: 7.0, w: 6, h: 0.3, fontSize: 10, color: C.accent3, margin: 0 } } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.45, h: 0.3, fontSize: 10, color: C.accent3, align: "right" },
});

// ---------------------------------------------------------------- helpers
const IMG_RATIO = 192 / 168; // Yale B crops are 168 x 192
function card(slide, x, y, w, h, name) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.08, fill: { color: C.background2 }, line: { type: "none" }, objectName: name,
  });
}
function numberBadge(slide, x, y, label, name) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: 0.5, h: 0.5, fill: { color: C.accent2 }, line: { type: "none" }, objectName: name + " circle" });
  slide.addText(label, { x, y, w: 0.5, h: 0.5, fontSize: 18, bold: true, color: C.text2, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: name + " number" });
}
function bullets(items, opts = {}) {
  return items.map((t, i) => ({
    text: t, options: { bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 6, ...opts },
  }));
}
function stat(slide, x, y, w, big, label, color, name) {
  slide.addText(big, { x, y, w, h: 0.95, fontSize: 48, bold: true, color, fontFace: THEME.headFontFace, margin: 0, valign: "bottom", isTextBox: true, objectName: name + " value" });
  slide.addText(label, { x, y: y + 1.0, w, h: 0.75, fontSize: 14, color: C.text2, margin: 0, valign: "top", isTextBox: true, objectName: name + " label" });
}
const pct = (v) => `${Math.round(v)} %`;
const r2 = (v) => (v < 0 ? "−" : "") + Math.abs(v).toFixed(2);
const chartText = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", titleFontFace: "+mn-lt" };
const chartFrame = {
  catAxisLabelColor: HEX.dk1, valAxisLabelColor: HEX.accent3, catAxisLabelFontSize: 12, valAxisLabelFontSize: 11,
  dataLabelFontSize: 11, dataLabelColor: HEX.dk1, valGridLine: { color: "DCE5F5", size: 0.75 }, catGridLine: { style: "none" },
  valAxisLineShow: false, showLegend: true, legendPos: "t", legendFontSize: 12, legendColor: HEX.dk1,
};
const DRAFT = "DRAFT text written by AI from the numbers. Rewrite the interpretation in your own words before submitting.";

// ================================================================ 1. Title
pres.addSection({ title: "Title" });
{
  const s = pres.addSlide({ masterName: "TITLE_LIGHT", sectionTitle: "Title" });
  s.addText("Mooney Faces vs. Computer Vision", { placeholder: "title" });
  s.addText("CompVP Project Part 1  ·  Can state-of-the-art vision systems still see a face in a Mooney image?", { placeholder: "body" });
  s.addText([
    { text: "Jakir Hussain Rifat", options: { bold: true, fontSize: 20, color: C.text2, breakLine: true } },
    { text: "MSc Artificial Intelligence  ·  FAU Erlangen-Nürnberg", options: { fontSize: 14, breakLine: true } },
    { text: "Computational Visual Perception  ·  November 2026", options: { fontSize: 14 } },
  ], { x: 0.7, y: 5.4, w: 6.3, h: 1.2, color: C.accent3, margin: 0, valign: "top", isTextBox: true, objectName: "author block" });
  // right: tinted panel with the original / Mooney pair
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.4, y: 0.75, w: 5.25, h: 6.0, rectRadius: 0.15, fill: { color: C.background2 }, line: { type: "none" }, objectName: "hero panel" });
  const w = 2.2, h = w * IMG_RATIO, gap = 0.25, x1 = 7.4 + (5.25 - 2 * w - gap) / 2, y = 1.45;
  s.addImage({ path: P("project", "Original", "face_065.png"), x: x1, y, w, h, altText: "Face lit from the side (Extended Yale B)", objectName: "hero original" });
  s.addImage({ path: P("project", "Mooney", "face_065.png"), x: x1 + w + gap, y, w, h, altText: "Mooney version of the same face", objectName: "hero mooney" });
  s.addText("original", { x: x1, y: y + h + 0.12, w, h: 0.3, fontSize: 13, bold: true, color: C.accent1, align: "center", margin: 0, isTextBox: true, objectName: "hero caption 1" });
  s.addText("Mooney", { x: x1 + w + gap, y: y + h + 0.12, w, h: 0.3, fontSize: 13, bold: true, color: C.text2, align: "center", margin: 0, isTextBox: true, objectName: "hero caption 2" });
  s.addText("Gaussian blur σ = 4 px, then exactly 40 % of the pixels set to white", { x: 7.75, y: y + h + 0.6, w: 4.55, h: 0.6, fontSize: 13, color: C.accent3, align: "center", margin: 0, isTextBox: true, objectName: "hero note" });
}

// ================================================================ 2. Approach
pres.addSection({ title: "Approach" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Approach" });
  s.addText("Approach: faces under extreme light, two vision systems", { placeholder: "title" });
  const cols = [
    ["1", "Data: faces under extreme light", [
      "Extended Yale Face Database B, cropped (Georghiades et al. 2001; Lee et al. 2005)",
      "100 frontal faces, all 38 people (2–3 each), 168 × 192 px, grayscale",
      "Light 20–85° from the left or right (50 / 50); mild, medium, strong",
      "File names give the true light direction: ground truth for the VLM",
    ]],
    ["2", "Mooney generation", [
      "Grayscale → Gaussian blur (σ = 4 px) → threshold",
      "Threshold found by binary search so that exactly 40 % of the pixels are white (method of Paper 1)",
      "40 % instead of 16 %: our crops have no black background, so 16 % left only highlights",
      "Top 10 selected by hand",
    ]],
    ["3", "Two systems, two questions", [
      "Depth Anything V2: does a Mooney still carry the 3D shape of the face?",
      "Qwen2.5-VL: is there a face, where does the light come from, how is the head turned? (inverse rendering)",
      "All 100 originals and 100 Mooneys; answers scored against the Yale B ground truth",
    ]],
  ];
  const cw = 3.85, gap = 0.3, x0 = 0.6, y0 = 1.45, ch = 5.25;
  cols.forEach(([n, head, items], i) => {
    const x = x0 + i * (cw + gap);
    card(s, x, y0, cw, ch, `approach card ${n}`);
    numberBadge(s, x + 0.3, y0 + 0.3, n, `approach badge ${n}`);
    s.addText(head, { x: x + 0.95, y: y0 + 0.25, w: cw - 1.15, h: 0.6, fontSize: 18, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true, objectName: `approach head ${n}` });
    s.addText(bullets(items), { x: x + 0.3, y: y0 + 1.05, w: cw - 0.55, h: ch - 1.3, fontSize: 14, color: C.text2, valign: "top", margin: 0, isTextBox: true, objectName: `approach text ${n}` });
  });
}

// ================================================================ 3. Subset
pres.addSection({ title: "Data" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Data" });
  s.addText("Selected subset: 10 originals and their Mooneys", { placeholder: "title" });
  const meta = {
    face_005: "medium · left", face_035: "strong · left", face_058: "mild · left", face_065: "strong · left", face_071: "strong · left",
    face_013: "mild · right", face_037: "medium · right", face_053: "mild · right", face_081: "medium · right", face_089: "strong · right",
  };
  const names = Object.keys(meta);
  const iw = 1.13, ih = iw * IMG_RATIO, step = 1.215, x0 = 0.6;
  const yO = 1.75, yM = yO + ih + 0.12;
  s.addText("Original", { x: x0, y: 1.3, w: 3, h: 0.35, fontSize: 14, bold: true, color: C.accent1, margin: 0, isTextBox: true, objectName: "row label original" });
  names.forEach((n, i) => {
    const x = x0 + i * step;
    s.addImage({ path: P("project", "Subset", "Original", n + ".png"), x, y: yO, w: iw, h: ih, altText: `${n} original`, objectName: `${n} original` });
    s.addImage({ path: P("project", "Subset", "Mooney", n + ".png"), x, y: yM, w: iw, h: ih, altText: `${n} Mooney`, objectName: `${n} mooney` });
    s.addText([
      { text: n, options: { bold: true, breakLine: true } }, { text: meta[n] },
    ], { x: x - 0.04, y: yM + ih + 0.06, w: iw + 0.08, h: 0.5, fontSize: 10, color: C.text2, align: "center", margin: 0, isTextBox: true, objectName: `${n} caption` });
  });
  s.addText([
    { text: "Mooney row: ", options: { bold: true, color: MOON } },
    { text: "the second row shows the same 10 faces as Mooney images (σ = 4 px, 40 % white).", options: { breakLine: true } },
    { text: "How I chose them: ", options: { bold: true } },
    { text: "Mooneys that look like random blobs at first sight but show a face on a second look; 10 different people, 5 lit from the left and 5 from the right, all three light strengths." },
  ], { x: 0.6, y: 5.55, w: 12.1, h: 1.1, fontSize: 14, color: C.text2, margin: 0, valign: "top", isTextBox: true, objectName: "subset note" });
}

// ================================================================ 4. Vision systems
pres.addSection({ title: "Vision systems" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Vision systems" });
  s.addText("Declaration of the vision systems used", { placeholder: "title" });
  const systems = [
    ["Vision system 1: monocular depth", ORIG, [
      ["Model", "Depth Anything V2 Small (depth-anything/Depth-Anything-V2-Small-hf)"],
      ["Size", "24.8 M parameters"],
      ["Software", "Hugging Face transformers 5.23, PyTorch 2.15 on Apple MPS"],
      ["Output", "relative depth per pixel; 8-bit PNG, near = bright (Result1)"],
      ["Speed", "about 15 images per second"],
    ]],
    ["Vision system 2: vision-language model", MOON, [
      ["Model", "Qwen2.5-VL 7B Instruct (Ollama: qwen2.5vl:7b)"],
      ["Size", "8.3 B parameters incl. vision encoder, Q4_K_M, 6.0 GB"],
      ["Software", "Ollama 0.40.16; temperature 0, seed 0, JSON output"],
      ["Output", "one JSON per image: face, light direction, head pose (Result2)"],
      ["Speed", "about 20 seconds per image"],
    ]],
  ];
  const cw = 5.9, gap = 0.3;
  systems.forEach(([head, col, rows], i) => {
    const x = 0.6 + i * (cw + gap), y = 1.45, h = 4.35;
    card(s, x, y, cw, h, `system card ${i + 1}`);
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: y + 0.32, w: 0.32, h: 0.32, fill: { color: col }, line: { type: "none" }, objectName: `system dot ${i + 1}` });
    s.addText(head, { x: x + 0.8, y: y + 0.2, w: cw - 1.0, h: 0.56, fontSize: 18, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true, objectName: `system head ${i + 1}` });
    const tbl = rows.map(([k, v]) => [
      { text: k, options: { bold: true, color: C.text1 } }, { text: v, options: { color: C.text2 } },
    ]);
    s.addTable(tbl, { x: x + 0.3, y: y + 0.95, w: cw - 0.6, colW: [1.15, cw - 1.75], fontSize: 14, valign: "top",
      border: { type: "none" }, margin: [0.04, 0.05, 0.08, 0], rowH: 0.62, objectName: `system table ${i + 1}` });
  });
  s.addText([
    { text: "Hardware: ", options: { bold: true, color: C.text1 } },
    { text: "MacBook Air M3, 16 GB RAM. Both systems run locally; no cloud API. The same prompt was used for every original and every Mooney image." },
  ], { x: 0.6, y: 6.05, w: 12.1, h: 0.6, fontSize: 14, color: C.text2, margin: 0, valign: "middle", isTextBox: true, objectName: "hardware note" });
}

// ================================================================ 5. Depth examples
pres.addSection({ title: "Results" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("Depth Anything V2: the 3D face is lost in the Mooney", { placeholder: "title" });
  const h = 5.45, w = h * (1600 / 1400);
  s.addImage({ path: P("figures", "depth_examples.png"), x: 0.6, y: 1.35, w, h, altText: "Original, its depth, Mooney and its depth for the best, median and worst face", objectName: "depth examples" });
  const x = 0.6 + w + 0.5, sw = W - 0.6 - x;
  stat(s, x, 1.45, sw, `r = ${r2(N.depth_r)}`, "mean Pearson r between original depth and Mooney depth (100 faces)", C.accent1, "stat depth");
  stat(s, x, 3.3, sw, `r = ${r2(N.depth_chance)}`, "chance level: original vs. the Mooney of a different face", C.accent3, "stat chance");
  s.addText("On originals the model finds the face shape (the nose is closest). On Mooneys the depth map is no closer to the true face than a random other face.",
    { x, y: 5.15, w: sw, h: 1.5, fontSize: 14, color: C.text2, margin: 0, valign: "top", isTextBox: true, objectName: "depth takeaway" });
  s.addNotes(DRAFT + "\nRows: best, median and worst face by correlation. Depth colormap: bright = near.");
}

// ================================================================ 6. Depth shortcut
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("Mooney depth follows black and white, not the face", { placeholder: "title" });
  const w = 6.3, h = w / 1.5;
  s.addImage({ path: P("figures", "depth_correlation_by_strength.png"), x: 0.6, y: 1.45, w, h, altText: "Box plot of the correlation per light strength and chance level", objectName: "depth boxplot" });
  s.addText("Correlation per light strength: all three groups stay at chance level.", { x: 0.6, y: 1.45 + h + 0.15, w, h: 0.6, fontSize: 14, color: C.text2, margin: 0, valign: "top", isTextBox: true, objectName: "boxplot caption" });
  const cx = 7.35, cw = W - 0.6 - cx;
  s.addChart(pres.charts.BAR, [
    { name: "Original", labels: ["|r| brightness vs. depth"], values: [Number(N.bd_orig.toFixed(2))] },
    { name: "Mooney", labels: ["|r| brightness vs. depth"], values: [Number(N.bd_mooney.toFixed(2))] },
  ], {
    x: cx, y: 1.35, w: cw, h: 3.3, barDir: "col", barGapWidthPct: 60, chartColors: [ORIG, MOON],
    valAxisMinVal: 0, valAxisMaxVal: 1, valAxisMajorUnit: 0.25, showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00",
    showTitle: true, title: "How much does depth follow pixel brightness?", titleFontSize: 14, titleColor: HEX.dk1,
    ...chartFrame, ...chartText, objectName: "brightness depth chart",
  });
  s.addText([
    { text: "Original: ", options: { bold: true, color: ORIG } },
    { text: "depth hardly depends on brightness; the model uses shape.", options: { breakLine: true } },
    { text: "Mooney: ", options: { bold: true, color: MOON } },
    { text: `depth splits into two layers: black region nearer in ${N.black_near} images, white nearer in ${N.white_near}, neither in ${100 - N.black_near - N.white_near}.` },
  ], { x: cx, y: 4.85, w: cw, h: 1.8, fontSize: 14, color: C.text2, margin: 0, valign: "top", paraSpaceAfter: 6, isTextBox: true, objectName: "shortcut text" });
  s.addNotes(DRAFT + "\n|r| = absolute Pearson correlation between pixel brightness and predicted depth, averaged over 100 images.");
}

// ================================================================ 7. VLM overall
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("Qwen2.5-VL: sees fewer faces and misreads light and pose", { placeholder: "title" });
  const labels = ["face detected", "light left/right correct", "light above/level/below correct", "head pose frontal (correct)"];
  const keys = ["face", "h_ok", "v_ok", "pose_ok"];
  s.addChart(pres.charts.BAR, [
    { name: "Original", labels, values: keys.map((k) => N.vlm[k][0]) },
    { name: "Mooney", labels, values: keys.map((k) => N.vlm[k][1]) },
  ], {
    x: 0.6, y: 1.35, w: 7.9, h: 5.3, barDir: "col", barGapWidthPct: 50, chartColors: [ORIG, MOON],
    valAxisMinVal: 0, valAxisMaxVal: 100, valAxisMajorUnit: 25, showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0",
    valAxisTitle: "% of 100 faces", showValAxisTitle: true, valAxisTitleFontSize: 12, valAxisTitleColor: HEX.dk2, valAxisTitleFontFace: "+mn-lt",
    ...chartFrame, ...chartText, objectName: "vlm accuracy chart",
  });
  const x = 9.0, sw = W - 0.6 - x;
  stat(s, x, 1.45, sw, `${pct(N.vlm.face[0])} → ${pct(N.vlm.face[1])}`, "faces recognised (original → Mooney)", C.accent1, "stat faces");
  stat(s, x, 3.3, sw, `${pct(N.vlm.pose_ok[0])} → ${pct(N.vlm.pose_ok[1])}`, "head pose correctly called frontal; Mooneys are often seen as turned heads", C.accent1, "stat pose");
  s.addText("Ground truth: every face is frontal; light direction from the Yale B file names.", { x, y: 5.35, w: sw, h: 1.2, fontSize: 14, color: C.text2, margin: 0, valign: "top", isTextBox: true, objectName: "vlm note" });
  s.addNotes(DRAFT);
}

// ================================================================ 8. VLM light + example
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("Light direction: clear on originals, mostly “unknown” on Mooneys", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [
    { name: "Original", labels: ["mild", "medium", "strong"], values: N.light_by_strength.orig },
    { name: "Mooney", labels: ["mild", "medium", "strong"], values: N.light_by_strength.mooney },
  ], {
    x: 0.6, y: 1.35, w: 5.6, h: 3.9, barDir: "col", barGapWidthPct: 50, chartColors: [ORIG, MOON],
    valAxisMinVal: 0, valAxisMaxVal: 100, valAxisMajorUnit: 25, showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0",
    showTitle: true, title: "% light left/right correct, by light strength", titleFontSize: 14, titleColor: HEX.dk1,
    ...chartFrame, ...chartText, objectName: "light by strength chart",
  });
  s.addText([
    { text: `Mooney: “unknown” in ${N.mooney_unknown_pct} % of images, but when it names a side it is right ${N.mooney_committed_correct} of ${N.mooney_committed} times.`, options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: `Original: light “above” for ${N.orig_above_pct} % of images (true for ${N.true_above_pct} %), a light-from-above prior.`, options: { bullet: true } },
  ], { x: 0.6, y: 5.4, w: 5.6, h: 1.3, fontSize: 14, color: C.text2, margin: 0, valign: "top", isTextBox: true, objectName: "light notes" });

  // example face_053
  const ex = 6.75, iw = 1.25, ih = iw * IMG_RATIO;
  s.addText("Example: face_053 (light from the right, above)", { x: ex, y: 1.4, w: W - 0.6 - ex, h: 0.4, fontSize: 16, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: "example head" });
  s.addImage({ path: P("project", "Original", "face_053.png"), x: ex, y: 1.95, w: iw, h: ih, altText: "face_053 original", objectName: "example original" });
  s.addImage({ path: P("project", "Mooney", "face_053.png"), x: ex + iw + 0.15, y: 1.95, w: iw, h: ih, altText: "face_053 Mooney", objectName: "example mooney" });
  const hdr = (t, col) => ({ text: t, options: { bold: true, color: col || C.text1, fill: { color: C.background2 } } });
  const rows = [
    [hdr("Question"), hdr("Truth"), hdr("Original", ORIG), hdr("Mooney", MOON)],
    ["contains face", "yes", "yes (1.0)", "yes (0.95)"],
    ["light horizontal", "right", "right", "unknown"],
    ["light vertical", "above", "above", "unknown"],
    ["head pose", "frontal", "frontal", "frontal"],
  ];
  const tw = W - 0.6 - ex;
  s.addTable(rows, { x: ex, y: 1.95 + ih + 0.25, w: tw, colW: [tw * 0.34, tw * 0.2, tw * 0.22, tw * 0.24], fontSize: 13, color: C.text2,
    border: { type: "solid", pt: 0.75, color: "D9D9D9" }, margin: [0.03, 0.08, 0.03, 0.08], rowH: 0.36, objectName: "example table" });
  s.addNotes(DRAFT + "\nExample answers copied from Result2/Original/face_053.json and Result2/Mooney/face_053.json.");
}

// ================================================================ 9. Tool
pres.addSection({ title: "Tool and code" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Tool and code" });
  s.addText("The Mooney tool: GUI and command line", { placeholder: "title" });
  const boxW = 5.95, boxH = 3.6, y0 = 1.35;
  [["gui_single.png", 2880 / 2108, "Single image: sliders for blur strength and % white pixels, live preview, measured white %"],
   ["gui_batch.png", 2880 / 1800, "Batch: a whole folder (100+ images) in one click"]].forEach(([f, ratio, cap], i) => {
    const bx = 0.6 + i * (boxW + 0.2);
    let w = boxW, h = w / ratio;
    if (h > boxH) { h = boxH; w = h * ratio; }
    const x = bx + (boxW - w) / 2, y = y0 + (boxH - h) / 2;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x - 0.06, y: y - 0.06, w: w + 0.12, h: h + 0.12, rectRadius: 0.06,
      fill: { color: C.background2 }, line: { color: HEX.accent6, width: 0.75 }, objectName: `gui frame ${i + 1}` });
    s.addImage({ path: P("figures", f), x, y, w, h, altText: cap, objectName: `gui screenshot ${i + 1}` });
    s.addText(cap, { x: bx, y: y0 + boxH + 0.15, w: boxW, h: 0.6, fontSize: 14, color: C.text1, margin: 0, valign: "top", isTextBox: true, objectName: `gui caption ${i + 1}` });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 5.85, w: 12.1, h: 0.75, rectRadius: 0.06, fill: { color: C.text2 }, line: { type: "none" }, objectName: "cli box" });
  s.addText([
    { text: "CLI:  ", options: { color: C.accent2, bold: true } },
    { text: "python cli.py generate data/selected project --blur 4 --white 40 --size 0", options: { color: C.background1, fontFace: "Courier New" } },
  ], { x: 0.85, y: 5.85, w: 11.7, h: 0.75, fontSize: 15, valign: "middle", margin: 0, isTextBox: true, objectName: "cli text" });
}

// ================================================================ 10. Code
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Tool and code" });
  s.addText("The code that generates the Mooneys", { placeholder: "title" });
  const h = 5.4, w = h * (1564 / 1102);
  s.addImage({ path: P("figures", "code_mooney.png"), x: 0.6, y: 1.3, w, h, altText: "find_threshold and make_mooney from mooney_tool/mooney.py", objectName: "code screenshot" });
  const x = 0.6 + w + 0.4, sw = W - 0.6 - x;
  const steps = [
    ["1", "Blur", "gaussian_filter with σ = blur_sigma sets the strength of the blur."],
    ["2", "Binary search", "find_threshold: too many white pixels → raise t, too few → lower t; 50 steps."],
    ["3", "Threshold", "blurred > t gives exactly white_pct % white: 40.00 % for all 100 images."],
  ];
  steps.forEach(([n, head, text], i) => {
    const y = 1.4 + i * 1.75;
    numberBadge(s, x, y, n, `code step ${n}`);
    s.addText(head, { x: x + 0.65, y, w: sw - 0.65, h: 0.5, fontSize: 18, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true, objectName: `code step head ${n}` });
    s.addText(text, { x: x + 0.65, y: y + 0.5, w: sw - 0.65, h: 1.1, fontSize: 14, color: C.text2, valign: "top", margin: 0, isTextBox: true, objectName: `code step text ${n}` });
  });
  s.addText("File: mooney_tool/mooney.py", { x, y: 6.55, w: sw, h: 0.3, fontSize: 11, color: C.accent3, margin: 0, isTextBox: true, objectName: "code file" });
}

// ================================================================ 11. AI usage
pres.addSection({ title: "AI usage" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "AI usage" });
  s.addText("Declaration of AI usage", { placeholder: "title" });
  const cols = [
    ["AI assistance (Claude Code, model Claude Opus 5.5; Claude chat)", HEX.accent2, [
      "Wrote the code under my direction: Mooney tool (CLI + GUI), dataset selection, model runs, analysis, submission check",
      "Proposed options: dataset mirror, parameter comparison grids, prompt design, a top-10 shortlist",
      "Built the figures and the slide layout",
      "Claude chat: helped me plan the project brief",
    ]],
    ["My decisions and work", ORIG, [
      "Topic and dataset (Extended Yale B) and the selection rule",
      "Mooney parameters σ = 4 px, 40 % white, after comparing grids",
      "Choice of both vision systems and of the questions in the prompt",
      "Final top-10 selection",
      "Reviewed and ran all code; interpretation of the results",
    ]],
  ];
  const cw = 5.9, gap = 0.3;
  cols.forEach(([head, col, items], i) => {
    const x = 0.6 + i * (cw + gap), y = 1.45, h = 4.6;
    card(s, x, y, cw, h, `ai card ${i + 1}`);
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: y + 0.36, w: 0.32, h: 0.32, fill: { color: col }, line: { type: "none" }, objectName: `ai dot ${i + 1}` });
    s.addText(head, { x: x + 0.8, y: y + 0.2, w: cw - 1.0, h: 0.65, fontSize: 17, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true, objectName: `ai head ${i + 1}` });
    s.addText(bullets(items), { x: x + 0.3, y: y + 1.05, w: cw - 0.6, h: h - 1.3, fontSize: 14, color: C.text2, valign: "top", margin: 0, isTextBox: true, objectName: `ai text ${i + 1}` });
  });
  s.addText("A full log of what the AI did and what I decided is kept in AI_USAGE.md.", { x: 0.6, y: 6.25, w: 12.1, h: 0.45, fontSize: 14, color: C.text2, margin: 0, valign: "middle", isTextBox: true, objectName: "ai log note" });
  s.addNotes("Check every line here is true for you before submitting. In particular, only keep 'interpretation of the results' if you rewrote the result texts yourself.");
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
