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
        fontSize: 42, bold: true, color: C.text2, valign: "bottom", align: "left", margin: 0 }, text: "" } },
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
        fontSize: 30, bold: true, color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } },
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
    text: t, options: { bullet: { indent: 16 }, breakLine: i < items.length - 1, paraSpaceAfter: 6, ...opts },
  }));
}
function stat(slide, x, y, w, big, label, color, name, size = 48) {
  slide.addText(big, { x, y, w, h: 0.95, fontSize: size, bold: true, color, fontFace: THEME.headFontFace, margin: 0, valign: "bottom", isTextBox: true, objectName: name + " value" });
  slide.addText(label, { x, y: y + 1.0, w, h: 0.75, fontSize: 14, color: C.text2, margin: 0, valign: "top", isTextBox: true, objectName: name + " label" });
}
const pct = (v) => `${Math.round(v)} %`;
const r2 = (v) => (v < 0 ? "−" : "") + Math.abs(v).toFixed(2);
const chartText = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", titleFontFace: "+mn-lt" };
const chartFrame = {
  catAxisLabelColor: HEX.dk1, valAxisLabelColor: HEX.accent3, catAxisLabelFontSize: 12, valAxisLabelFontSize: 11,
  dataLabelFontSize: 11, dataLabelColor: HEX.dk1, valGridLine: { color: "DCE5F5", size: 0.75 }, catGridLine: { style: "none" },
  valAxisLineShow: false, showLegend: true, legendPos: "t", legendFontSize: 12, legendColor: HEX.dk1,
};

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
  const w = 2.3, h = w * IMG_RATIO, gap = 0.25, x1 = 7.4 + (5.25 - 2 * w - gap) / 2, y = 0.75 + (6.0 - (h + 1.25)) / 2;
  s.addImage({ path: P("project", "Original", "face_065.png"), x: x1, y, w, h, altText: "Face lit from the side (Extended Yale B)", objectName: "hero original" });
  s.addImage({ path: P("project", "Mooney", "face_065.png"), x: x1 + w + gap, y, w, h, altText: "Mooney version of the same face", objectName: "hero mooney" });
  s.addText("original", { x: x1, y: y + h + 0.12, w, h: 0.3, fontSize: 13, bold: true, color: C.accent1, align: "center", margin: 0, isTextBox: true, objectName: "hero caption 1" });
  s.addText("Mooney", { x: x1 + w + gap, y: y + h + 0.12, w, h: 0.3, fontSize: 13, bold: true, color: C.text2, align: "center", margin: 0, isTextBox: true, objectName: "hero caption 2" });
  s.addText("Blur σ = 4 px, then exactly 40 % of the pixels set to white", { x: 7.75, y: y + h + 0.6, w: 4.55, h: 0.6, fontSize: 13, color: C.accent3, align: "center", margin: 0, isTextBox: true, objectName: "hero note" });
  s.addNotes("Part 1 of the CompVP project. Humans can see a face, and even its 3D shape, in a two-tone Mooney image. I test whether two current vision systems can do the same, using 100 faces under strong side light.");
}

// ================================================================ 2. Approach
pres.addSection({ title: "Approach" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Approach" });
  s.addText("Approach: faces under extreme light, two vision systems", { placeholder: "title" });
  const cols = [
    ["1", "Data: faces under extreme light", [
      "Extended Yale Face Database B, cropped (Georghiades et al. 2001; Lee et al. 2005)",
      "100 frontal faces, all 38 people (2–3 each), 168 × 192 px, grayscale",
      "Light 20–85° from the left or right (50 / 50); mild, medium, strong",
      "File names give the true light direction: ground truth for the VLM",
    ]],
    ["2", "Mooney generation", [
      "Grayscale → Gaussian blur (σ = 4 px) → threshold",
      "Threshold found by binary search so that exactly 40 % of the pixels are white (method of Paper 1)",
      "40 % instead of 16 %: our crops have no black background, so 16 % left only highlights",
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
    s.addText(head, { x: x + 0.95, y: y0 + 0.18, w: cw - 1.15, h: 0.76, fontSize: 18, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true, objectName: `approach head ${n}` });
    s.addText(bullets(items, { paraSpaceAfter: 10 }), { x: x + 0.3, y: y0 + 1.1, w: cw - 0.55, h: ch - 1.3, fontSize: 16, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: `approach text ${n}` });
  });
  s.addNotes("Data: the Extended Yale Face Database B photographs every face under 64 light directions, and the direction is in the file name, so I know the true light direction for every image. I selected 100 images with a fixed rule and seed. Mooney generation follows Paper 1: blur, then a threshold found by binary search so that an exact share of pixels is white. I use 40 % instead of 16 % because our crops contain only the face. Then two vision systems answer two questions: does the 3D shape survive, and can a vision-language model still find the face and the light?");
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
  const yO = 1.7, yM = yO + ih + 0.45;
  s.addText("Original", { x: x0, y: yO - 0.42, w: 3, h: 0.35, fontSize: 14, bold: true, color: C.accent1, margin: 0, isTextBox: true, objectName: "row label original" });
  s.addText("Mooney (σ = 4 px, 40 % white)", { x: x0, y: yM - 0.4, w: 5, h: 0.35, fontSize: 14, bold: true, color: MOON, margin: 0, isTextBox: true, objectName: "row label mooney" });
  names.forEach((n, i) => {
    const x = x0 + i * step;
    s.addImage({ path: P("project", "Subset", "Original", n + ".png"), x, y: yO, w: iw, h: ih, altText: `${n} original`, objectName: `${n} original` });
    s.addImage({ path: P("project", "Subset", "Mooney", n + ".png"), x, y: yM, w: iw, h: ih, altText: `${n} Mooney`, objectName: `${n} mooney` });
    s.addText([
      { text: n, options: { bold: true, breakLine: true } }, { text: meta[n] },
    ], { x: x - 0.04, y: yM + ih + 0.06, w: iw + 0.08, h: 0.5, fontSize: 10, color: C.text2, align: "center", margin: 0, isTextBox: true, objectName: `${n} caption` });
  });
  s.addText([
    { text: "How I chose them: ", options: { bold: true, color: C.text2 } },
    { text: "Mooneys that look like random blobs at first sight but show a face on a second look; 10 different people, 5 lit from the left and 5 from the right, all three light strengths." },
  ], { x: 0.6, y: 5.75, w: 12.1, h: 0.8, fontSize: 14, color: C.text1, margin: 0, valign: "top", isTextBox: true, objectName: "subset note" });
  s.addNotes("These are the 10 Mooneys I selected by hand from the 100, shown above their originals. A good Mooney looks like random black and white patches at first, but the face appears after a moment: eyes as dark holes, the nose and the lips as one shadow edge. I avoided images that are almost half black and half white (too simple) and images with many tiny blobs (too noisy). The selection covers 10 different people, both light sides and all three light strengths.");
}

// ================================================================ 4. Vision systems
pres.addSection({ title: "Vision systems" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Vision systems" });
  s.addText("Declaration of the vision systems used", { placeholder: "title" });
  const systems = [
    ["Vision system 1: monocular depth", ORIG, [
      ["Model", "Depth Anything V2 Small (depth-anything/Depth-Anything-V2-Small-hf)"],
      ["Size", "24.8 M parameters"],
      ["Software", "Hugging Face transformers 5.23, PyTorch 2.15 on Apple MPS"],
      ["Output", "relative depth per pixel; 8-bit PNG, near = bright (Result1)"],
      ["Speed", "about 15 images per second"],
    ]],
    ["Vision system 2: vision-language model", MOON, [
      ["Model", "Qwen2.5-VL 7B Instruct (Ollama: qwen2.5vl:7b)"],
      ["Size", "8.3 B parameters incl. vision encoder, Q4_K_M, 6.0 GB"],
      ["Software", "Ollama 0.40.16; temperature 0, seed 0, JSON output"],
      ["Output", "one JSON per image: face, light direction, head pose (Result2)"],
      ["Speed", "about 20 seconds per image"],
    ]],
  ];
  const cw = 5.9, gap = 0.3;
  systems.forEach(([head, col, rows], i) => {
    const x = 0.6 + i * (cw + gap), y = 1.45, h = 3.95;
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
    { text: "MacBook Air M3, 16 GB RAM. Both systems run locally; no cloud API. The same prompt was used for every original and every Mooney image." },
  ], { x: 0.6, y: 5.65, w: 12.1, h: 0.7, fontSize: 15, color: C.text2, margin: 0, valign: "middle", isTextBox: true, objectName: "hardware note" });
  s.addNotes("Both systems were chosen for the hardware I have: a MacBook Air M3 with 16 GB RAM. Depth Anything V2 Small is a small monocular depth model and runs on the Apple GPU. Qwen2.5-VL 7B runs locally in Ollama; temperature 0 and a fixed seed make the answers repeatable. Every image, original and Mooney, gets exactly the same prompt, and the answers are stored as JSON in Result2.");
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
  s.addNotes("Rows: the best, median and worst face by correlation; colour: bright = near. On the original images the model finds the face: the nose is closest, the cheeks fall away. For each face I correlated the depth map of the original with the depth map of its Mooney. The mean is about zero, the same as when I pair an original with the Mooney of a different person. So the Mooney depth carries no more information about this face's shape than a random other face does.");
}

// ================================================================ 6. Depth shortcut
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("Mooney depth follows black and white, not the face", { placeholder: "title" });
  const w = 6.3, h = w / 1.5;
  s.addImage({ path: P("figures", "depth_correlation_by_strength.png"), x: 0.6, y: 1.45, w, h, altText: "Box plot of the correlation per light strength and chance level", objectName: "depth boxplot" });
  s.addText("Correlation per light strength: all groups stay around chance level; only a few mild-light faces keep some shape.", { x: 0.6, y: 1.45 + h + 0.15, w, h: 0.7, fontSize: 14, color: C.text2, margin: 0, valign: "top", isTextBox: true, objectName: "boxplot caption" });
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
  s.addNotes("Left: the correlation from the previous slide split by light strength. Medium and strong light stay around zero; a few mild-light faces keep some shape. Right: what the model uses instead. |r| is the absolute correlation between pixel brightness and predicted depth. On originals it is low (0.13), so depth comes from shape. On Mooneys it is high (0.72): the model treats the black and the white region as two layers at different depths, usually with the black region in front. It separates figure and ground but does not reconstruct the face.");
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
  stat(s, x, 1.45, sw, `${pct(N.vlm.face[0])} → ${pct(N.vlm.face[1])}`, "faces recognised (original → Mooney)", C.accent1, "stat faces", 38);
  stat(s, x, 3.3, sw, `${pct(N.vlm.pose_ok[0])} → ${pct(N.vlm.pose_ok[1])}`, "head pose correctly called frontal; Mooneys are often seen as turned heads", C.accent1, "stat pose", 38);
  s.addText("Ground truth: every face is frontal; light direction from the Yale B file names.", { x, y: 5.35, w: sw, h: 1.2, fontSize: 14, color: C.text2, margin: 0, valign: "top", isTextBox: true, objectName: "vlm note" });
  s.addNotes("Same prompt for originals and Mooneys, scored against the ground truth. On originals the model sees a face every time and almost always calls the head frontal. On Mooneys it still finds a face in two thirds of the images, so it is not answering 'yes' blindly. The largest drop is head pose: the sharp edge between light and shadow is read as the outline of a turned head. Light and shape are confused, which is exactly the problem Mooney images pose.");
}

// ================================================================ 8. VLM light + example
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("Light direction: read on originals, “unknown” on Mooneys", { placeholder: "title" });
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
    { text: `Mooney: “unknown” in ${N.mooney_unknown_pct} % of images, but when it names a side it is right ${N.mooney_committed_correct} of ${N.mooney_committed} times.`, options: { bullet: { indent: 16 }, breakLine: true, paraSpaceAfter: 8 } },
    { text: `Original: light “above” for ${N.orig_above_pct} % of images (true for ${N.true_above_pct} %), a light-from-above prior.`, options: { bullet: { indent: 16 } } },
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
  s.addNotes("On originals the light direction gets easier with stronger side light: 15 % correct for mild light, 85 % for strong light. On Mooneys the model mostly answers 'unknown', but in the few cases where it names a side it is right 19 of 21 times. On originals it says 'light from above' for every image, although this is true for only 28 %; this resembles the light-from-above prior known from human vision. The example on the right is copied from the two JSON files of face_053.");
}

// ================================================================ 9. Takeaways
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Results" });
  s.addText("Takeaways: the 3D face does not survive the Mooney", { placeholder: "title" });
  const cols = [
    ["1", "Shape is not recovered", [
      `Mooney depth vs. original depth: r = ${r2(N.depth_r)}, chance ${r2(N.depth_chance)}`,
      `Depth follows the black/white regions (|r| = ${N.bd_mooney.toFixed(2)})`,
    ]],
    ["2", "Recognition drops, light and shape mix", [
      `Faces recognised: ${pct(N.vlm.face[0])} → ${pct(N.vlm.face[1])}`,
      `Frontal pose: ${pct(N.vlm.pose_ok[0])} → ${pct(N.vlm.pose_ok[1])}; shadow edges read as a turned head`,
    ]],
    ["3", "Link to Paper 1 and next steps", [
      "Paper 1: all models drop on Mooney faces, CNNs the most; inverse rendering (analysis-by-synthesis) matches humans best",
      "Part 3: compare with an inverse-rendering model and with the simulated fly visual system",
    ]],
  ];
  const cw = 3.85, gap = 0.3, y0 = 1.45, ch = 3.95;
  cols.forEach(([n, head, items], i) => {
    const x = 0.6 + i * (cw + gap);
    card(s, x, y0, cw, ch, `takeaway card ${n}`);
    numberBadge(s, x + 0.3, y0 + 0.3, n, `takeaway badge ${n}`);
    s.addText(head, { x: x + 0.95, y: y0 + 0.22, w: cw - 1.15, h: 0.66, fontSize: 17, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true, objectName: `takeaway head ${n}` });
    s.addText(bullets(items, { paraSpaceAfter: 10 }), { x: x + 0.3, y: y0 + 1.1, w: cw - 0.55, h: ch - 1.35, fontSize: 16, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: `takeaway text ${n}` });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 5.65, w: 12.1, h: 0.85, rectRadius: 0.08, fill: { color: C.text2 }, line: { type: "none" }, objectName: "bottom line box" });
  s.addText([
    { text: "Bottom line:  ", options: { bold: true, color: C.accent2 } },
    { text: "both systems see black and white patches, not a lit 3D face; the step humans make with Mooney images is missing.", options: { color: C.background1 } },
  ], { x: 0.9, y: 5.65, w: 11.5, h: 0.85, fontSize: 17, valign: "middle", margin: 0, isTextBox: true, objectName: "bottom line text" });
  s.addNotes("Summary of both systems. Neither model recovers the 3D face from a Mooney image: depth falls to chance level and follows the black and white regions, and the language model confuses shadow edges with the outline of the head. This fits Paper 1, where all models lost accuracy on Mooney faces, the CNN the most, and only inverse-rendering models that explain the image through shape and illumination matched human judgements. A natural next step for Part 3 is to compare these results with an inverse-rendering approach and with the simulated fly visual system from Part 2.");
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
  s.addNotes("The tool has a GUI (Gradio) and a command line. In the GUI the sliders set the blur strength and the percentage of white pixels; the result and the measured share of white pixels update immediately, together with the computed threshold. The batch tab processes a whole folder or a set of uploaded files and offers all results as a ZIP. The submission itself was generated with the command line shown at the bottom.");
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
    ["3", "Threshold", "blurred > t gives exactly white_pct % white: 40.00 % for all 100 images."],
  ];
  steps.forEach(([n, head, text], i) => {
    const y = 1.4 + i * 1.75;
    numberBadge(s, x, y, n, `code step ${n}`);
    s.addText(head, { x: x + 0.65, y, w: sw - 0.65, h: 0.5, fontSize: 18, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true, objectName: `code step head ${n}` });
    s.addText(text, { x: x + 0.65, y: y + 0.5, w: sw - 0.65, h: 0.85, fontSize: 14, color: C.text2, valign: "top", margin: 0, isTextBox: true, objectName: `code step text ${n}` });
  });
  s.addText("File: mooney_tool/mooney.py. Defaults in the signature; the submission calls it with σ = 4, white_pct = 40, size = 0.", { x, y: 6.32, w: sw, h: 0.55, fontSize: 11, color: C.accent3, margin: 0, isTextBox: true, objectName: "code file" });
  s.addNotes("make_mooney converts the image to grayscale and blurs it with a Gaussian of standard deviation blur_sigma. find_threshold then searches for the threshold t: if more pixels than wanted are above t, t goes up; otherwise it goes down. Because the share of white pixels can only fall when t rises, 50 halving steps are enough to hit the target exactly. Pixels above t become white, all others black.");
}

// ================================================================ 11. AI usage
pres.addSection({ title: "AI usage" });
{
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "AI usage" });
  s.addText("Declaration of AI usage", { placeholder: "title" });
  const cols = [
    ["AI assistance (Claude Code, model Claude Opus 5.5; Claude chat)", HEX.accent2, [
      "Wrote the code under my direction: Mooney tool (CLI + GUI), dataset selection, model runs, analysis, submission check",
      "Proposed options: dataset mirror, parameter grids, prompt design, a top-10 shortlist",
      "Built the figures and slides and drafted the result texts",
      "Claude chat: helped me plan the project brief",
    ]],
    ["My decisions and work", ORIG, [
      "Topic and dataset (Extended Yale B) and the selection rule",
      "Mooney parameters σ = 4 px, 40 % white, after comparing grids",
      "Choice of both vision systems and of the prompt questions",
      "Final top-10 selection",
      "Reviewed all code, results and slide texts; responsible for the content",
    ]],
  ];
  const cw = 5.9, gap = 0.3;
  cols.forEach(([head, col, items], i) => {
    const x = 0.6 + i * (cw + gap), y = 1.45, h = 4.1;
    card(s, x, y, cw, h, `ai card ${i + 1}`);
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: y + 0.36, w: 0.32, h: 0.32, fill: { color: col }, line: { type: "none" }, objectName: `ai dot ${i + 1}` });
    s.addText(head, { x: x + 0.8, y: y + 0.2, w: cw - 1.0, h: 0.65, fontSize: 17, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true, objectName: `ai head ${i + 1}` });
    s.addText(bullets(items, { paraSpaceAfter: 8 }), { x: x + 0.3, y: y + 1.05, w: cw - 0.6, h: h - 1.25, fontSize: 15, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: `ai text ${i + 1}` });
  });
  s.addText("A full log of what the AI did and what I decided is kept in AI_USAGE.md.", { x: 0.6, y: 5.8, w: 12.1, h: 0.45, fontSize: 14, color: C.text2, margin: 0, valign: "middle", isTextBox: true, objectName: "ai log note" });
  s.addNotes("AI was used as allowed in the course: Claude Code wrote the code and drafted the slides under my direction. The research decisions are mine: the dataset and selection rule, the Mooney parameters, the two vision systems and their questions, and the top-10 selection. I reviewed every script, result and slide text.");
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
