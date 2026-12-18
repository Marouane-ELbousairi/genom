/**
 * Master BIAM defence deck — Marouane El Bousairi, supervised by Yasmine Chakkor.
 * Build:  node build_deck.js      ->  Sex_Hormones_Chromosomes_Defence.pptx
 * All figures come from the project's own results (results/*.parquet).
 */
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/Users/cybernox/.claude/skills/synced/2cd17822-6942-4ade-9d9b-264cfff7a5ce_62731302-06ba-4b65-8f1b-29b8c52fad29/pptx/scripts/apply_theme.js");

// ── Theme: deep plum dominant, teal = chromosome X, amber = chromosome Y / hormones
const THEME = {
  name: "Sex Genomics",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "17141B", lt1: "FFFFFF",
    dk2: "3A2233", lt2: "F5F2F4",
    accent1: "7D1D4E", // plum   — dominant
    accent2: "1F6E7B", // teal   — chromosome X
    accent3: "C27A08", // amber  — chromosome Y / hormones
    accent4: "4A4E57", // slate  — neutral / unexplained
    accent5: "2E7D4F", // green  — validated
    accent6: "A32C2C", // red    — limitation
    hlink: "1F6E7B", folHlink: "7D1D4E",
  },
};
const HEX = THEME.colors;
const pres = new pptxgen();
const C = pres.SchemeColor;

pres.layout = "LAYOUT_WIDE";              // 13.3 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.author = "Marouane El Bousairi";
pres.title = "Hormones, Sex Chromosomes and Gene Expression";
pres.subject = "Master BIAM defence";

const W = 13.33, H = 7.5, M = 0.7;
const FOOT = "Marouane El Bousairi  ·  Master BIAM  ·  Supervised by Yasmine Chakkor";

// ── Layouts ────────────────────────────────────────────────────────────────
pres.defineSlideMaster({
  title: "TITLE_DARK", background: { color: C.accent1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 2.0, w: 8.3, h: 1.5,
        fontSize: 40, bold: true, color: C.background1, valign: "bottom" }, text: " " } },
    { placeholder: { options: { name: "body", type: "body", x: M, y: 3.6, w: 8.3, h: 1.0,
        fontSize: 17, color: "E9D7E2", valign: "top" }, text: " " } },
  ],
});

pres.defineSlideMaster({
  title: "SECTION", background: { color: C.tx2 || C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 3.0, w: W - 2 * M, h: 1.2,
        fontSize: 34, bold: true, color: C.background1, valign: "middle" }, text: " " } },
    { placeholder: { options: { name: "body", type: "body", x: M, y: 4.2, w: W - 2 * M, h: 0.8,
        fontSize: 16, color: "D9C6D2" }, text: " " } },
  ],
});

const footerObjects = [
  { text: { text: FOOT, options: { x: M, y: H - 0.52, w: 8.5, h: 0.3, fontSize: 9,
      color: C.accent4, isTextBox: true, margin: 0 } } },
  { placeholder: { options: { name: "slideNumber", type: "sldNum", x: W - M - 0.6, y: H - 0.52,
      w: 0.6, h: 0.3, fontSize: 9, color: C.accent4, align: "right" }, text: " " } },
];

pres.defineSlideMaster({
  title: "CONTENT", background: { color: C.background1 },
  objects: [
    ...footerObjects,
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.45, w: W - 2 * M, h: 0.85,
        fontSize: 30, bold: true, color: C.accent1, valign: "middle" }, text: " " } },
    { placeholder: { options: { name: "body", type: "body", x: M, y: 1.5, w: W - 2 * M, h: 5.3,
        fontSize: 16, color: C.text1 }, text: " " } },
  ],
});

pres.defineSlideMaster({
  title: "TITLEONLY", background: { color: C.background1 },
  objects: [
    ...footerObjects,
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.45, w: W - 2 * M, h: 0.85,
        fontSize: 30, bold: true, color: C.accent1, valign: "middle" }, text: " " } },
  ],
});

pres.defineSlideMaster({
  title: "CHART", background: { color: C.background1 },
  objects: [
    ...footerObjects,
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.45, w: W - 2 * M, h: 0.85,
        fontSize: 30, bold: true, color: C.accent1, valign: "middle" }, text: " " } },
    { placeholder: { options: { name: "chart", type: "chart", x: M, y: 1.5, w: 8.0, h: 4.9,
        color: C.text1 }, text: " " } },
    { placeholder: { options: { name: "body", type: "body", x: 9.0, y: 1.55, w: W - M - 9.0, h: 4.8,
        fontSize: 14, color: C.text1 }, text: " " } },
  ],
});

pres.defineSlideMaster({
  title: "CLOSING", background: { color: C.accent1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 2.6, w: W - 2 * M, h: 1.2,
        fontSize: 38, bold: true, color: C.background1, valign: "middle" }, text: " " } },
    { placeholder: { options: { name: "body", type: "body", x: M, y: 3.9, w: W - 2 * M, h: 1.6,
        fontSize: 16, color: "E9D7E2" }, text: " " } },
  ],
});

// ── Helpers ────────────────────────────────────────────────────────────────
const chartBase = () => ({
  showTitle: false, showLegend: false,
  catAxisLabelColor: HEX.dk1, valAxisLabelColor: HEX.accent4,
  catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 12, valAxisLabelFontSize: 11,
  dataLabelFontFace: "+mn-lt", dataLabelFontSize: 11, dataLabelColor: HEX.dk1,
  valGridLine: { color: "E6E1E4", size: 1 }, catGridLine: { style: "none" },
  chartColors: [HEX.accent1],
  showValue: true, dataLabelPosition: "outEnd",
  barGapWidthPct: 45,
});

/** Rounded card with a subtle tint; returns the y of its bottom edge. */
function card(slide, { x, y, w, h, name, fill = C.background2 }) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: "E6E1E4", width: 1 },
    objectName: name,
  });
  return y + h;
}

/** Numbered or lettered badge — the deck's repeated motif. */
function badge(slide, { x, y, label, color = C.accent1, d = 0.42 }) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color }, line: { color }, objectName: `badge-${label}` });
  slide.addText(label, { x, y, w: d, h: d, fontSize: 13, bold: true, color: C.background1,
    align: "center", valign: "middle", margin: 0, isTextBox: true });
}

function bullets(items, opts = {}) {
  return items.map((t, i) => ({
    text: typeof t === "string" ? t : t.text,
    options: Object.assign({ bullet: true, paraSpaceAfter: 10, breakLine: i < items.length - 1 },
      typeof t === "object" ? t.options : {}, opts),
  }));
}

function statTile(slide, { x, y, w, value, label, color = C.accent1 }) {
  slide.addText(value, { x, y, w, h: 0.75, fontSize: 40, bold: true, color, align: "left",
    margin: 0, isTextBox: true, objectName: `stat-${label}` });
  slide.addText(label, { x, y: y + 0.7, w, h: 0.32, fontSize: 12, color: C.accent4,
    margin: 0, isTextBox: true });
}

// ═══════════════════════════════════════════════════════════════════════════
// 1 — Title
// ═══════════════════════════════════════════════════════════════════════════
pres.addSection({ title: "Opening" });
let s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Opening" });
s.addText("MASTER BIAM  ·  RESEARCH PROJECT DEFENCE", { x: M, y: 1.45, w: 8, h: 0.35,
  fontSize: 12, bold: true, color: "D9A9C4", charSpacing: 2, isTextBox: true, margin: 0 });
s.addText("Hormones, Sex Chromosomes and Gene Expression", { placeholder: "title" });
s.addText("Separating hormonal, chromosomal and interaction effects on sex differences in gene expression",
  { placeholder: "body" });
s.addText([
  { text: "Presented by  ", options: { color: "C9A3B8", fontSize: 13 } },
  { text: "MAROUANE EL BOUSAIRI", options: { bold: true, fontSize: 15, breakLine: true } },
  { text: "Supervised by  ", options: { color: "C9A3B8", fontSize: 13 } },
  { text: "Yasmine Chakkor", options: { bold: true, fontSize: 15, breakLine: true } },
  { text: "Master BIAM  ·  December 2026", options: { color: "C9A3B8", fontSize: 12 } },
], { x: M, y: 5.1, w: 7.5, h: 1.5, color: "FFFFFF", isTextBox: true, margin: 0 });
// motif: the three factors of the study
["Hormones", "Sex chromosomes", "Interaction"].forEach((t, i) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 9.3, y: 2.1 + i * 0.95, w: 3.3, h: 0.72,
    rectRadius: 0.08, fill: { color: "FFFFFF", transparency: 85 }, line: { color: "FFFFFF", width: 1, transparency: 60 },
    objectName: `factor-${i}` });
  s.addText(t, { x: 9.55, y: 2.1 + i * 0.95, w: 3.0, h: 0.72, fontSize: 14, bold: true,
    color: "FFFFFF", valign: "middle", margin: 0, isTextBox: true });
});
s.addNotes("Good morning. My name is Marouane El Bousairi. Under the supervision of Yasmine Chakkor, I built an integrative bioinformatics pipeline that asks a precise question: for a given gene, how much of the expression difference between sexes is hormonal, how much is chromosomal, and do the two interact?");

// ═══════════════════════════════════════════════════════════════════════════
// 2 — Agenda
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "TITLEONLY", sectionTitle: "Opening" });
s.addText("Agenda", { placeholder: "title" });
const agenda = [
  ["1", "Context and central question", "Why sex differences in gene expression matter"],
  ["2", "The problem", "Why the question cannot be answered in humans alone"],
  ["3", "Proposed solution", "What this project contributes to bioinformatics"],
  ["4", "Data and pipeline", "11 datasets, 6 analysis steps, 5 integrated tools"],
  ["5", "Results", "Sex, hormones, chromosomes and their interaction"],
  ["6", "Validation and limitations", "Positive controls and what the data cannot show"],
];
agenda.forEach((row, i) => {
  const x = i < 3 ? M : 6.95, y = 1.65 + (i % 3) * 1.65;
  card(s, { x, y, w: 5.65, h: 1.35, name: `agenda-${i}` });
  badge(s, { x: x + 0.28, y: y + 0.26, label: row[0] });
  s.addText(row[1], { x: x + 0.9, y: y + 0.2, w: 4.5, h: 0.4, fontSize: 16, bold: true,
    color: C.text1, margin: 0, isTextBox: true });
  s.addText(row[2], { x: x + 0.9, y: y + 0.63, w: 4.6, h: 0.55, fontSize: 12, color: C.accent4,
    margin: 0, isTextBox: true });
});
s.addNotes("Six parts. I will spend most of the time on the results and on what they do not allow me to claim.");

// ═══════════════════════════════════════════════════════════════════════════
// 3 — Context
// ═══════════════════════════════════════════════════════════════════════════
pres.addSection({ title: "Problem" });
s = pres.addSlide({ masterName: "TITLEONLY", sectionTitle: "Problem" });
s.addText("Sex differences are everywhere in cardiovascular biology", { placeholder: "title" });
s.addText(bullets([
  "Cardiovascular disease differs between men and women in age of onset, plaque composition, symptoms and drug response.",
  "Thousands of genes are expressed at different levels in the two sexes, in every tissue measured.",
  "Yet most transcriptomic studies still treat sex as a nuisance variable to be corrected away, not as a biological factor to be explained.",
]), { x: M, y: 1.55, w: 7.1, h: 2.6, fontSize: 16, color: C.text1, isTextBox: true });
card(s, { x: 8.15, y: 1.55, w: 4.48, h: 4.4, name: "context-stats" });
[["11", "public datasets integrated", C.accent1],
 ["2,196", "GTEx cardiovascular samples", C.accent2],
 ["~75 M", "gene × sample measurements", C.accent3],
 ["4", "technologies harmonised", C.accent4]].forEach((t, i) => {
  statTile(s, { x: 8.5, y: 1.78 + i * 1.07, w: 3.9, value: t[0], label: t[1], color: t[2] });
});
s.addText("Two consequences for the field: effects measured only in men are generalised to everyone, and genuine sex-specific mechanisms are never identified.",
  { x: M, y: 4.5, w: 7.1, h: 1.2, fontSize: 15, italic: true, color: C.accent1, isTextBox: true });
s.addNotes("The motivation is practical: when sex is removed as a covariate, the mechanism behind the difference is never studied.");

// ═══════════════════════════════════════════════════════════════════════════
// 4 — Central question
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "TITLEONLY", sectionTitle: "Problem" });
s.addText("The central question", { placeholder: "title" });
card(s, { x: M, y: 1.5, w: W - 2 * M, h: 1.5, name: "question", fill: C.accent1 });
s.addText("For a given gene, what share of the expression difference between sexes is associated with hormonal regulation, what share with the sex chromosome complement, and is there an interaction between the two?",
  { x: M + 0.45, y: 1.6, w: W - 2 * M - 0.9, h: 1.3, fontSize: 19, bold: true, color: "FFFFFF",
    valign: "middle", isTextBox: true, margin: 0 });
[["H", "Hormonal effect", "Oestradiol, testosterone and their receptors act on target genes throughout life.", C.accent3],
 ["X", "Chromosomal effect", "Gene dosage from XX versus XY, and genes escaping X inactivation.", C.accent2],
 ["?", "Interaction", "The same hormone may act differently depending on the chromosome complement.", C.accent1],
].forEach((f, i) => {
  const x = M + i * 4.08;
  card(s, { x, y: 3.35, w: 3.78, h: 2.6, name: `factor-card-${i}` });
  badge(s, { x: x + 0.32, y: 3.62, label: f[0], color: f[3], d: 0.52 });
  s.addText(f[1], { x: x + 0.32, y: 4.3, w: 3.2, h: 0.4, fontSize: 16, bold: true, color: C.text1,
    margin: 0, isTextBox: true });
  s.addText(f[2], { x: x + 0.32, y: 4.75, w: 3.2, h: 1.1, fontSize: 13, color: C.accent4,
    margin: 0, isTextBox: true });
});
s.addNotes("Everything in this project is built to answer this one sentence, gene by gene.");

// ═══════════════════════════════════════════════════════════════════════════
// 5 — The problem: confounding
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "TITLEONLY", sectionTitle: "Problem" });
s.addText("Why humans alone cannot answer it", { placeholder: "title" });
s.addText("In humans the two factors are confounded by nature: a person with XX chromosomes almost always has an ovarian hormonal environment, and a person with XY a testicular one. No statistical model can separate two variables that never vary independently.",
  { x: M, y: 1.45, w: W - 2 * M, h: 0.9, fontSize: 16, color: C.text1, isTextBox: true });
// confounding diagram
card(s, { x: M, y: 2.5, w: 5.9, h: 3.4, name: "human-case" });
s.addText("Human cohorts", { x: M + 0.35, y: 2.7, w: 5.2, h: 0.4, fontSize: 17, bold: true, color: C.text1, margin: 0, isTextBox: true });
[["XX", "ovarian hormones", C.accent2], ["XY", "testicular hormones", C.accent3]].forEach((r, i) => {
  const y = 3.3 + i * 0.95;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M + 0.35, y, w: 1.15, h: 0.62, rectRadius: 0.08,
    fill: { color: r[2] }, line: { color: r[2] }, objectName: `hum-chr-${i}` });
  s.addText(r[0], { x: M + 0.35, y, w: 1.15, h: 0.62, fontSize: 15, bold: true, color: "FFFFFF",
    align: "center", valign: "middle", margin: 0, isTextBox: true });
  s.addText("always together with", { x: M + 1.65, y: y + 0.03, w: 1.6, h: 0.56, fontSize: 10,
    color: C.accent4, valign: "middle", margin: 0, isTextBox: true });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: M + 3.35, y, w: 2.1, h: 0.62, rectRadius: 0.08,
    fill: { color: C.background1 }, line: { color: r[2], width: 1.5 }, objectName: `hum-h-${i}` });
  s.addText(r[1], { x: M + 3.35, y, w: 2.1, h: 0.62, fontSize: 11, color: C.text1,
    align: "center", valign: "middle", margin: 0, isTextBox: true });
});
s.addText("Effects cannot be separated", { x: M + 0.35, y: 5.25, w: 5.2, h: 0.4, fontSize: 13,
  bold: true, color: C.accent6, margin: 0, isTextBox: true });

card(s, { x: 7.0, y: 2.5, w: 5.63, h: 3.4, name: "fcg-case" });
s.addText("Four Core Genotypes mouse model", { x: 7.35, y: 2.7, w: 5.0, h: 0.4, fontSize: 17,
  bold: true, color: C.text1, margin: 0, isTextBox: true });
s.addText("The Sry gene is moved off the Y chromosome, so chromosome complement and gonadal type vary independently. Hormone treatment is then applied on top.",
  { x: 7.35, y: 3.12, w: 4.95, h: 0.95, fontSize: 12, color: C.accent4, margin: 0, isTextBox: true });
["XX", "XY−", "XXSry", "XY−Sry"].forEach((g, i) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.35 + i * 1.26, y: 4.2, w: 1.1, h: 0.62,
    rectRadius: 0.08, fill: { color: i < 2 ? C.accent2 : C.accent3 }, line: { color: i < 2 ? C.accent2 : C.accent3 },
    objectName: `fcg-g-${i}` });
  s.addText(g, { x: 7.35 + i * 1.26, y: 4.2, w: 1.1, h: 0.62, fontSize: 12, bold: true,
    color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true });
});
s.addText("× 3 hormone treatments: none, testosterone, oestradiol", { x: 7.35, y: 4.95, w: 5.0,
  h: 0.35, fontSize: 12, color: C.text1, margin: 0, isTextBox: true });
s.addText("Effects can be separated", { x: 7.35, y: 5.25, w: 5.0, h: 0.4, fontSize: 13, bold: true,
  color: C.accent5, margin: 0, isTextBox: true });
s.addNotes("This is the methodological heart of the project. The mouse model is not a convenience: it is the only design in which the two factors are not confounded.");

// ═══════════════════════════════════════════════════════════════════════════
// 6 — Proposed solution
// ═══════════════════════════════════════════════════════════════════════════
pres.addSection({ title: "Solution" });
s = pres.addSlide({ masterName: "TITLEONLY", sectionTitle: "Solution" });
s.addText("Proposed solution and contribution", { placeholder: "title" });
const pillars = [
  ["A", "Cross-species design", "The mouse FCG model breaks the confounding; five human cardiovascular tissues anchor the findings in human biology.", C.accent1],
  ["B", "One harmonised schema", "Microarray, RNA-seq, TPM tables and ChIP-seq peaks reduced to a single 17-field schema, normalised at scale with PySpark.", C.accent2],
  ["C", "Variance decomposition", "Per gene and per tissue, the expression variance is split into hormone, gonad, chromosome and interaction shares.", C.accent3],
  ["D", "Explainable, validated AI", "A graph attention network benchmarked against baselines, SHAP attribution, and a conditional VAE checked against the linear model.", C.accent4],
];
pillars.forEach((p, i) => {
  const y = 1.5 + i * 1.24;
  card(s, { x: M, y, w: W - 2 * M, h: 1.15, name: `pillar-${i}` });
  badge(s, { x: M + 0.3, y: y + 0.35, label: p[0], color: p[3], d: 0.48 });
  s.addText(p[1], { x: M + 1.0, y: y + 0.15, w: 3.3, h: 0.5, fontSize: 16, bold: true,
    color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  s.addText(p[2], { x: M + 4.3, y: y + 0.15, w: 7.3, h: 0.85, fontSize: 13, color: C.accent4,
    valign: "middle", margin: 0, isTextBox: true });
});
s.addText("Not a new algorithm: a reproducible chain that turns a biological question into a quantity every gene can be scored on.",
  { x: M, y: 6.48, w: W - 2 * M, h: 0.38, fontSize: 14, italic: true, color: C.accent1, isTextBox: true, margin: 0 });
s.addNotes("If the jury remembers one slide, it should be this one: the value added is the decomposition and the honesty of the pipeline around it.");

// ═══════════════════════════════════════════════════════════════════════════
// 7 — Data
// ═══════════════════════════════════════════════════════════════════════════
pres.addSection({ title: "Data and pipeline" });
s = pres.addSlide({ masterName: "TITLEONLY", sectionTitle: "Data and pipeline" });
s.addText("Datasets integrated", { placeholder: "title" });
const head = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: HEX.accent1 }, fontSize: 12 } });
const rows = [
  [head("Dataset"), head("What it provides"), head("Scale"), head("Technology")],
  ["GSE176033", "Four Core Genotypes: chromosome × gonad × hormone", "115 samples, mouse", "Microarray"],
  ["GTEx v8", "Human reference, 5 cardiovascular tissues", "2,196 samples", "RNA-seq"],
  ["GSE145079", "Isogenic hiPSC: XX, XY, XXY, X0", "9 cell lines", "RNA-seq"],
  ["GSE193817", "Aortic smooth muscle cells, 151 donors", "284 samples", "RNA-seq"],
  ["GSE212695", "Healthy human heart, four chambers", "20 samples", "RNA-seq"],
  ["GSE115112", "Oestradiol response, breast organoids", "39 samples", "RNA-seq"],
  ["GSE86457", "Androgen response, neural stem cells", "40 samples", "RNA-seq"],
  ["GSE171709", "Oestradiol on vascular progenitors", "12 samples", "Microarray"],
  ["GSE287081", "Atherosclerosis candidates in endothelium", "24 samples", "RNA-seq"],
  ["GSE43292", "Carotid plaque versus intact tissue", "64 samples, 32 patients", "Microarray"],
  ["ENCSR000BKN", "ESR1 binding sites near target genes", "9,896 peaks", "ChIP-seq"],
];
s.addTable(rows, {
  x: M, y: 1.45, w: W - 2 * M, colW: [1.9, 5.4, 2.6, 2.03], fontSize: 11.5, fontFace: "+mn-lt",
  color: HEX.dk1, border: { type: "solid", color: "E6E1E4", pt: 1 },
  rowH: 0.36, valign: "middle", margin: [0.04, 0.09, 0.04, 0.09],
  fill: { color: "FFFFFF" }, objectName: "dataset-table",
});
s.addText("Sizes are the samples deposited in the repository, verified against the metadata rather than taken from the publication abstracts.",
  { x: M, y: 6.3, w: W - 2 * M, h: 0.4, fontSize: 11, italic: true, color: C.accent4, isTextBox: true, margin: 0 });
s.addNotes("Every size on this table was checked against the GEO metadata. For GSE212695 the deposit holds 20 samples from 7 donors, not the 31 individuals quoted in the abstract.");

// ═══════════════════════════════════════════════════════════════════════════
// 8 — Pipeline
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "TITLEONLY", sectionTitle: "Data and pipeline" });
s.addText("Pipeline architecture", { placeholder: "title" });
const steps = [
  ["1", "Collection and harmonisation", "Download, probe to gene mapping, common schema, sex inference", C.accent1],
  ["2", "Sex-biased expression", "Differential expression in five human tissues, adjusted for age and quality", C.accent2],
  ["3", "Hormonal regulation", "Oestradiol and androgen response across four cell systems", C.accent3],
  ["4", "Chromosome dosage", "XX, XY, XXY and X0 isogenic comparison, X inactivation escape", C.accent2],
  ["5", "Hormone × chromosome", "Type II ANOVA and variance decomposition in the FCG model", C.accent1],
  ["6", "Integration and delivery", "Regulatory graph, explainable AI, conditional VAE, dashboards, web app", C.accent4],
];
steps.forEach((st, i) => {
  const x = M + (i % 3) * 4.08, y = 1.5 + Math.floor(i / 3) * 1.75;
  card(s, { x, y, w: 3.78, h: 1.5, name: `step-${i}` });
  badge(s, { x: x + 0.28, y: y + 0.26, label: st[0], color: st[3] });
  s.addText(st[1], { x: x + 0.85, y: y + 0.22, w: 2.75, h: 0.5, fontSize: 14, bold: true,
    color: C.text1, margin: 0, isTextBox: true });
  s.addText(st[2], { x: x + 0.28, y: y + 0.78, w: 3.25, h: 0.65, fontSize: 11.5, color: C.accent4,
    margin: 0, isTextBox: true });
});
card(s, { x: M, y: 5.1, w: W - 2 * M, h: 1.45, name: "tools", fill: C.background2 });
s.addText("Five tools integrated into the same project", { x: M + 0.35, y: 5.22, w: 6, h: 0.35,
  fontSize: 14, bold: true, color: C.text1, margin: 0, isTextBox: true });
[["A", "PySpark pipeline"], ["B", "Statistical analyses"], ["C", "Graph + GAT"], ["D", "Power BI"], ["E", "Conditional VAE"]]
  .forEach((t, i) => {
    const x = M + 0.35 + i * 2.37;
    badge(s, { x, y: 5.72, label: t[0], color: C.accent1, d: 0.38 });
    s.addText(t[1], { x: x + 0.46, y: 5.7, w: 1.8, h: 0.42, fontSize: 12, color: C.text1,
      valign: "middle", margin: 0, isTextBox: true });
  });
s.addNotes("Six analysis steps; the five tools of the specification map onto them rather than sitting beside them.");

// ═══════════════════════════════════════════════════════════════════════════
// 9 — Step 1 harmonisation
// ═══════════════════════════════════════════════════════════════════════════
pres.addSection({ title: "Results" });
s = pres.addSlide({ masterName: "TITLEONLY", sectionTitle: "Results" });
s.addText("Step 1 — Harmonisation and metadata recovery", { placeholder: "title" });
s.addText(bullets([
  { text: "One schema for every dataset: 17 fields covering sex, chromosome complement, gonad, hormone, dose, tissue, donor and batch.", options: {} },
  { text: "Probe to gene mapping for each array platform, Ensembl identifiers resolved through GENCODE v26, mouse to human orthologues through MGI.", options: {} },
  { text: "Sex was missing from four datasets. It was inferred from chromosome Y genes relative to XIST, each measured against the sample median.", options: {} },
]), { x: M, y: 1.5, w: 7.3, h: 2.5, fontSize: 15, color: C.text1, isTextBox: true });
card(s, { x: M, y: 4.1, w: 7.3, h: 1.9, name: "sex-inference", fill: C.background2 });
s.addText("Validation of the inference", { x: M + 0.3, y: 4.25, w: 4, h: 0.35, fontSize: 14,
  bold: true, color: C.text1, margin: 0, isTextBox: true });
s.addText("100 % agreement on GSE212695 and GSE287081, the two datasets where GEO records the sex. The method then revealed that GSE171709 and GSE86457 are entirely male cell lines, which is not stated in their metadata and changes how their hormone results must be read.",
  { x: M + 0.3, y: 4.62, w: 6.7, h: 1.2, fontSize: 12.5, color: C.accent4, margin: 0, isTextBox: true });
card(s, { x: 8.3, y: 1.5, w: 4.33, h: 4.5, name: "harmonisation-stats" });
[["17", "metadata fields in the common schema", C.accent1],
 ["100 %", "accuracy of the sex inference", C.accent5],
 ["2", "all-male cell lines discovered", C.accent3],
 ["954 MB", "normalised expression written", C.accent2]].forEach((t, i) => {
  statTile(s, { x: 8.62, y: 1.72 + i * 1.09, w: 3.7, value: t[0], label: t[1], color: t[2] });
});
s.addNotes("The sex inference is a small methodological result in itself: it recovered a metadata field that two published datasets do not report.");

// ═══════════════════════════════════════════════════════════════════════════
// 10 — Tool A PySpark
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "TITLEONLY", sectionTitle: "Results" });
s.addText("Tool A — PySpark ingestion and harmonisation", { placeholder: "title" });
s.addText(bullets([
  "Fourteen datasets unioned into a single long table of roughly 75 million gene by sample rows.",
  "Normalisation chosen per technology: log2 CPM for counts, log2 TPM, or intensities already in log scale.",
  "Per-gene z-scores computed inside each dataset with a window partitioned by dataset and gene, so technologies stay comparable.",
  "Chromosome annotation attached through a broadcast join; aggregates written as partitioned Parquet.",
]), { x: M, y: 1.5, w: 7.3, h: 3.0, fontSize: 15, color: C.text1, isTextBox: true });
card(s, { x: M, y: 4.6, w: 7.3, h: 1.6, name: "spark-qc", fill: C.background2 });
s.addText("Built-in quality control", { x: M + 0.3, y: 4.72, w: 5, h: 0.35, fontSize: 14, bold: true,
  color: C.text1, margin: 0, isTextBox: true });
s.addText("The job ends by printing the mean female minus male difference per chromosome class. Chromosome Y returns about minus 8.5 in log2 units in every GTEx tissue, and chromosome X a small positive value. Obtaining the expected biology from the pipeline itself is the strongest check that harmonisation is correct.",
  { x: M + 0.3, y: 5.08, w: 6.7, h: 1.0, fontSize: 12.5, color: C.accent4, margin: 0, isTextBox: true });
card(s, { x: 8.3, y: 1.5, w: 4.33, h: 4.7, name: "spark-stats" });
[["75 M", "gene × sample rows processed", C.accent1],
 ["14", "datasets unioned", C.accent2],
 ["6 min", "end-to-end on a MacBook Air M4", C.accent3],
 ["−8.5", "log2 chrY, females vs males", C.accent5]].forEach((t, i) => {
  statTile(s, { x: 8.62, y: 1.78 + i * 1.12, w: 3.7, value: t[0], label: t[1], color: t[2] });
});
s.addNotes("Spark is justified here by the row count and by the need to apply a different normalisation per technology in one pass.");

// ═══════════════════════════════════════════════════════════════════════════
// 11 — Step 2 sex DE  (chart)
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "CHART", sectionTitle: "Results" });
s.addText("Step 2 — Sex-biased genes in human tissues", { placeholder: "title" });
s.addChart([
  { type: pres.ChartType.bar, data: [
    { name: "Autosomes", labels: ["Tibial artery", "Aorta", "Heart, ventricle", "Heart, atrium", "Coronary artery"], values: [346, 403, 119, 105, 29] },
    { name: "Chromosome X", labels: ["Tibial artery", "Aorta", "Heart, ventricle", "Heart, atrium", "Coronary artery"], values: [45, 43, 32, 32, 28] },
    { name: "Chromosome Y", labels: ["Tibial artery", "Aorta", "Heart, ventricle", "Heart, atrium", "Coronary artery"], values: [15, 15, 13, 14, 15] },
  ] },
], Object.assign({}, chartBase(), {
  placeholder: "chart", barDir: "bar", barGrouping: "stacked",
  chartColors: [HEX.accent4, HEX.accent2, HEX.accent3],
  showLegend: true, legendPos: "b", legendColor: HEX.dk1, legendFontFace: "+mn-lt", legendFontSize: 11,
  dataLabelPosition: "ctr", dataLabelColor: "FFFFFF",
  valAxisTitle: "Genes with adjusted p below 0.05", showValAxisTitle: true,
  valAxisTitleColor: HEX.accent4, valAxisTitleFontFace: "+mn-lt", valAxisTitleFontSize: 11,
}));
s.addText([
  { text: "Model", options: { bold: true, fontSize: 14, color: HEX.accent1, breakLine: true } },
  { text: "Expression ~ sex + age + RNA quality + ischaemic time + death category, fitted gene by gene with moderated variance.", options: { fontSize: 13, breakLine: true, paraSpaceAfter: 12 } },
  { text: "Reading", options: { bold: true, fontSize: 14, color: HEX.accent1, breakLine: true } },
  { text: "From 72 to 461 genes depending on the tissue. Sex chromosomes are massively over-represented: in the coronary artery they account for nearly 60 % of the hits, although they carry a small fraction of expressed genes.", options: { fontSize: 13, breakLine: true, paraSpaceAfter: 12 } },
  { text: "This is the expected signal, and it confirms the pipeline measures sex rather than noise.", options: { fontSize: 13, italic: true, color: HEX.accent4 } },
], { placeholder: "body" });
s.addNotes("Note the coronary artery: the smallest sample size, the fewest autosomal hits, but the same number of Y genes. Statistical power affects autosomes, not the Y chromosome.");

// ═══════════════════════════════════════════════════════════════════════════
// 12 — Step 3 hormones (chart)
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "CHART", sectionTitle: "Results" });
s.addText("Step 3 — Hormonal regulation", { placeholder: "title" });
s.addChart([
  { type: pres.ChartType.bar, data: [{ name: "log2 fold change",
    labels: ["MYH15", "C5AR2", "POU3F2", "NXNL2", "LRP2", "CISH", "SLITRK4", "PGR"],
    values: [2.16, 1.93, 1.85, 1.83, 1.73, 1.58, 1.57, 1.46] }] },
], Object.assign({}, chartBase(), {
  placeholder: "chart", barDir: "bar", chartColors: [HEX.accent3],
  valAxisTitle: "log2 fold change, 24 h oestradiol versus control", showValAxisTitle: true,
  valAxisTitleColor: HEX.accent4, valAxisTitleFontFace: "+mn-lt", valAxisTitleFontSize: 11,
}));
s.addText([
  { text: "Four cell systems tested", options: { bold: true, fontSize: 14, color: HEX.accent1, breakLine: true } },
  { text: "Breast organoids responded to oestradiol at 6 h and 24 h. Endothelial overexpression of PLVAP moved 1,125 genes.", options: { fontSize: 13, breakLine: true, paraSpaceAfter: 10 } },
  { text: "A negative result, reported as such", options: { bold: true, fontSize: 14, color: HEX.accent6, breakLine: true } },
  { text: "Vascular progenitors showed no response, and neural stem cells only one gene. Both studies have three replicates, and in GSE171709 the hormone effect is confounded with 30 extra hours of culture.", options: { fontSize: 13, breakLine: true, paraSpaceAfter: 10 } },
  { text: "PGR, the progesterone receptor, is a textbook oestrogen target. The pipeline recovers it without being told.", options: { fontSize: 13, italic: true, color: HEX.accent4 } },
], { placeholder: "body" });
s.addNotes("I keep the negative results in the deck because they are informative: they point at design limits, not at biology.");

// ═══════════════════════════════════════════════════════════════════════════
// 13 — Step 4 chromosome dosage (chart)
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "CHART", sectionTitle: "Results" });
s.addText("Step 4 — Sex chromosome dosage", { placeholder: "title" });
s.addChart([
  { type: pres.ChartType.bar, data: [
    { name: "XIST", labels: ["X0", "XX", "XY", "XXY"], values: [2.44, 10.08, 0.92, 10.45] },
    { name: "RPS4Y1", labels: ["X0", "XX", "XY", "XXY"], values: [4.68, 4.69, 8.54, 8.57] },
  ] },
], Object.assign({}, chartBase(), {
  placeholder: "chart", barDir: "col", chartColors: [HEX.accent2, HEX.accent3],
  showLegend: true, legendPos: "b", legendColor: HEX.dk1, legendFontFace: "+mn-lt", legendFontSize: 11,
  valAxisTitle: "Mean expression, log2 CPM", showValAxisTitle: true,
  valAxisTitleColor: HEX.accent4, valAxisTitleFontFace: "+mn-lt", valAxisTitleFontSize: 11,
  dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0",
}));
s.addText([
  { text: "Isogenic design", options: { bold: true, fontSize: 14, color: HEX.accent1, breakLine: true } },
  { text: "Nine induced pluripotent stem cell lines that differ only in their sex chromosomes.", options: { fontSize: 13, breakLine: true, paraSpaceAfter: 10 } },
  { text: "Result", options: { bold: true, fontSize: 14, color: HEX.accent1, breakLine: true } },
  { text: "XIST switches on whenever a second X must be silenced, including in XXY. RPS4Y1 switches on only when a Y is present. Both behave exactly as predicted.", options: { fontSize: 13, breakLine: true, paraSpaceAfter: 10 } },
  { text: "Across the whole chromosome, median XX versus XY expression is the same as for autosomes: dosage is compensated, and only escape genes depart from it.", options: { fontSize: 13, italic: true, color: HEX.accent4 } },
], { placeholder: "body" });
s.addNotes("The X0 line is a single sample, so it is shown as descriptive only and never tested statistically.");

// ═══════════════════════════════════════════════════════════════════════════
// 14 — Step 5 interaction — CORE
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "CHART", sectionTitle: "Results" });
s.addText("Step 5 — Hormone × chromosome: the core result", { placeholder: "title" });
s.addChart([
  { type: pres.ChartType.bar, data: [
    { name: "Hormone", labels: ["Liver", "Inguinal adipose"], values: [1991, 1693] },
    { name: "Gonad", labels: ["Liver", "Inguinal adipose"], values: [180, 324] },
    { name: "Chromosome", labels: ["Liver", "Inguinal adipose"], values: [8, 6] },
    { name: "Interaction", labels: ["Liver", "Inguinal adipose"], values: [0, 0] },
  ] },
], Object.assign({}, chartBase(), {
  placeholder: "chart", barDir: "col",
  chartColors: [HEX.accent3, HEX.accent1, HEX.accent2, HEX.accent6],
  showLegend: true, legendPos: "b", legendColor: HEX.dk1, legendFontFace: "+mn-lt", legendFontSize: 11,
  valAxisTitle: "Genes with adjusted p below 0.05", showValAxisTitle: true,
  valAxisTitleColor: HEX.accent4, valAxisTitleFontFace: "+mn-lt", valAxisTitleFontSize: 11,
}));
s.addText([
  { text: "Model per gene and tissue", options: { bold: true, fontSize: 14, color: HEX.accent1, breakLine: true } },
  { text: "Expression ~ chromosome + hormone + gonad + chromosome × hormone, type II F tests, with the variance split into four shares plus a residual.", options: { fontSize: 13, breakLine: true, paraSpaceAfter: 10 } },
  { text: "Answer to the central question", options: { bold: true, fontSize: 14, color: HEX.accent1, breakLine: true } },
  { text: "Hormonal regulation dominates, the gonadal effect follows, the chromosome complement touches only a handful of genes, and no interaction survives multiple-testing correction with five animals per group.", options: { fontSize: 13, breakLine: true, paraSpaceAfter: 10 } },
  { text: "Absence of evidence, not evidence of absence: the interaction share still ranks candidate genes for a better-powered study.", options: { fontSize: 13, italic: true, color: HEX.accent6 } },
], { placeholder: "body" });
s.addNotes("This is the slide the jury will question. The honest claim is the hierarchy: hormone far above gonad, gonad above chromosome, interaction not detectable at this sample size.");

// ═══════════════════════════════════════════════════════════════════════════
// 15 — Tool C graph + models
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "CHART", sectionTitle: "Results" });
s.addText("Tool C — Regulatory graph and model benchmark", { placeholder: "title" });
s.addChart([
  { type: pres.ChartType.bar, data: [
    { name: "AUROC", labels: ["XGBoost + neighbours", "GCN", "XGBoost", "GAT", "Random"], values: [0.775, 0.757, 0.754, 0.690, 0.500] },
    { name: "AUPRC", labels: ["XGBoost + neighbours", "GCN", "XGBoost", "GAT", "Random"], values: [0.111, 0.127, 0.110, 0.104, 0.028] },
  ] },
], Object.assign({}, chartBase(), {
  placeholder: "chart", barDir: "bar", chartColors: [HEX.accent1, HEX.accent3],
  showLegend: true, legendPos: "b", legendColor: HEX.dk1, legendFontFace: "+mn-lt", legendFontSize: 11,
  dataLabelFormatCode: "0.000",
}));
s.addText([
  { text: "Graph", options: { bold: true, fontSize: 14, color: HEX.accent1, breakLine: true } },
  { text: "17,660 genes and 41,435 edges: transcription factor to target, ESR1 ChIP-seq peaks within 10 kb of a transcription start site, and co-expression.", options: { fontSize: 13, breakLine: true, paraSpaceAfter: 10 } },
  { text: "Task", options: { bold: true, fontSize: 14, color: HEX.accent1, breakLine: true } },
  { text: "Predict whether a gene is sex-biased in GTEx from hormonal, chromosomal and graph features. Chromosome Y genes are excluded or the task would be trivial.", options: { fontSize: 13, breakLine: true, paraSpaceAfter: 10 } },
  { text: "The attention network is the weakest of the four. Reporting that is part of the result.", options: { fontSize: 13, italic: true, color: HEX.accent6 } },
], { placeholder: "body" });
s.addNotes("With 172 positive genes and a sparse graph, attention has little to exploit. The simple neighbour-averaging baseline is enough.");

// ═══════════════════════════════════════════════════════════════════════════
// 16 — SHAP
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "CHART", sectionTitle: "Results" });
s.addText("Explainable AI — what the model actually uses", { placeholder: "title" });
s.addChart([
  { type: pres.ChartType.bar, data: [{ name: "Share of SHAP importance",
    labels: ["Atherosclerosis features", "Genomic position", "Hormone response", "Chromosome features", "Graph position"],
    values: [0.667, 0.177, 0.109, 0.024, 0.023] }] },
], Object.assign({}, chartBase(), {
  placeholder: "chart", barDir: "bar", chartColors: [HEX.accent1],
  dataLabelFormatCode: "0.0%",
  valAxisTitle: "Share of mean absolute SHAP value", showValAxisTitle: true,
  valAxisTitleColor: HEX.accent4, valAxisTitleFontFace: "+mn-lt", valAxisTitleFontSize: 11,
}));
s.addText([
  { text: "Why explainability matters here", options: { bold: true, fontSize: 14, color: HEX.accent1, breakLine: true } },
  { text: "A prediction of sex bias is only useful if we can say which family of evidence produced it. SHAP gives that per gene and in aggregate.", options: { fontSize: 13, breakLine: true, paraSpaceAfter: 10 } },
  { text: "Two biases I report rather than hide", options: { bold: true, fontSize: 14, color: HEX.accent6, breakLine: true } },
  { text: "Genomic position largely captures mean expression, which is really statistical power. And FCG features are zero for genes without a mouse orthologue, which mechanically lowers their importance.", options: { fontSize: 13, breakLine: true } },
], { placeholder: "body" });
s.addNotes("An explainability plot that is not interrogated is decoration. These two biases are the reason the chromosome share looks so small here.");

// ═══════════════════════════════════════════════════════════════════════════
// 17 — CVAE
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "CHART", sectionTitle: "Results" });
s.addText("Tool E — Conditional VAE and counterfactuals", { placeholder: "title" });
s.addChart([
  { type: pres.ChartType.bar, data: [
    { name: "Liver", labels: ["Ovaries to testes", "None to testosterone", "None to oestradiol", "XX to XY"], values: [0.951, 0.879, 0.847, 0.742] },
    { name: "Adipose", labels: ["Ovaries to testes", "None to testosterone", "None to oestradiol", "XX to XY"], values: [0.962, 0.720, 0.851, 0.612] },
  ] },
], Object.assign({}, chartBase(), {
  placeholder: "chart", barDir: "bar", chartColors: [HEX.accent1, HEX.accent2],
  showLegend: true, legendPos: "b", legendColor: HEX.dk1, legendFontFace: "+mn-lt", legendFontSize: 11,
  dataLabelFormatCode: "0.00",
  valAxisTitle: "Correlation with the linear model coefficients", showValAxisTitle: true,
  valAxisTitleColor: HEX.accent4, valAxisTitleFontFace: "+mn-lt", valAxisTitleFontSize: 11,
}));
s.addText([
  { text: "Design", options: { bold: true, fontSize: 14, color: HEX.accent1, breakLine: true } },
  { text: "An encoder and decoder conditioned on chromosome, gonad and hormone, with a gradient-reversal adversary that keeps condition information out of the latent space.", options: { fontSize: 13, breakLine: true, paraSpaceAfter: 10 } },
  { text: "Counterfactual", options: { bold: true, fontSize: 14, color: HEX.accent1, breakLine: true } },
  { text: "A real sample is encoded, then decoded under a changed condition. The difference estimates that factor's effect without assuming linearity.", options: { fontSize: 13, breakLine: true, paraSpaceAfter: 10 } },
  { text: "Every counterfactual is checked against the linear model before it is shown.", options: { fontSize: 13, italic: true, color: HEX.accent5 } },
], { placeholder: "body" });
s.addNotes("The validation column is what makes this usable. Without it, a counterfactual is an unfalsifiable claim.");

// ═══════════════════════════════════════════════════════════════════════════
// 18 — Delivery: Power BI + app
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "TITLEONLY", sectionTitle: "Results" });
s.addText("Tool D and delivery — from results to usable products", { placeholder: "title" });
card(s, { x: M, y: 1.5, w: 5.9, h: 2.4, name: "powerbi" });
badge(s, { x: M + 0.32, y: 1.75, label: "D", color: C.accent1, d: 0.5 });
s.addText("Power BI star schema", { x: M + 1.0, y: 1.78, w: 4.5, h: 0.45, fontSize: 17, bold: true,
  color: C.text1, valign: "middle", margin: 0, isTextBox: true });
s.addText("Two dimension tables and six fact tables exported as CSV: differential results, variance decomposition, expression statistics, SHAP importance, counterfactual effects and model metrics. DAX measures are provided for the hormonal, chromosomal and interaction shares.",
  { x: M + 0.32, y: 2.4, w: 5.3, h: 1.35, fontSize: 13, color: C.accent4, margin: 0, isTextBox: true });

card(s, { x: 7.0, y: 1.5, w: 5.63, h: 2.4, name: "app" });
badge(s, { x: 7.32, y: 1.75, label: "W", color: C.accent2, d: 0.5 });
s.addText("Interactive gene explorer", { x: 8.0, y: 1.78, w: 4.4, h: 0.45, fontSize: 17, bold: true,
  color: C.text1, valign: "middle", margin: 0, isTextBox: true });
s.addText("A nine-tab application: select a gene and read its sex bias, hormone response, chromosome dosage, interaction plot, regulatory neighbours, SHAP explanation, counterfactuals and pathway enrichment. A plain-language user manual ships with it.",
  { x: 7.32, y: 2.4, w: 5.0, h: 1.35, fontSize: 13, color: C.accent4, margin: 0, isTextBox: true });

card(s, { x: M, y: 4.1, w: W - 2 * M, h: 2.0, name: "repro", fill: C.background2 });
s.addText("Reproducibility", { x: M + 0.35, y: 4.25, w: 5, h: 0.4, fontSize: 16, bold: true,
  color: C.text1, margin: 0, isTextBox: true });
s.addText(bullets([
  "A single command rebuilds everything from the raw downloads: make all.",
  "Every download URL, threshold and software version is pinned in configuration files.",
  "Full run on a MacBook Air M4: about 45 minutes, 365 MB of raw data, no cluster required.",
]), { x: M + 0.35, y: 4.68, w: 11.4, h: 1.3, fontSize: 13, color: C.accent4, isTextBox: true, margin: 0 });
s.addNotes("Reproducibility was a design requirement: the jury can rerun the whole pipeline on a laptop.");

// ═══════════════════════════════════════════════════════════════════════════
// 19 — Validation
// ═══════════════════════════════════════════════════════════════════════════
pres.addSection({ title: "Critical assessment" });
s = pres.addSlide({ masterName: "TITLEONLY", sectionTitle: "Critical assessment" });
s.addText("Validation — three independent positive controls", { placeholder: "title" });
[["1", "Chromosome signal", "Chromosome Y expression is about 8.5 log2 units lower in females across all five GTEx tissues, and chromosome X slightly higher.", "Harmonisation is correct", C.accent2],
 ["2", "Hormone signal", "In oestradiol-treated cells the top enriched pathway is Estrogen Response Early, with adjusted p = 1.0 × 10⁻⁵.", "Hormonal analysis is correct", C.accent3],
 ["3", "Chromosome biology", "XX versus XY contrasts in stem cells are enriched for histone demethylases KDM5C, KDM5D, KDM6A and UTY.", "Chromosomal analysis is correct", C.accent1],
].forEach((v, i) => {
  const y = 1.5 + i * 1.62;
  card(s, { x: M, y, w: W - 2 * M, h: 1.45, name: `control-${i}` });
  badge(s, { x: M + 0.3, y: y + 0.5, label: v[0], color: v[4], d: 0.46 });
  s.addText(v[1], { x: M + 0.95, y: y + 0.18, w: 3.1, h: 0.5, fontSize: 15, bold: true,
    color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  s.addText(v[2], { x: M + 0.95, y: y + 0.68, w: 7.6, h: 0.65, fontSize: 12.5, color: C.accent4,
    margin: 0, isTextBox: true });
  s.addText(v[3], { x: 9.2, y: y + 0.45, w: 3.2, h: 0.55, fontSize: 13, bold: true,
    color: C.accent5, align: "right", valign: "middle", margin: 0, isTextBox: true });
});
s.addText("None of these results was targeted by the analysis. They emerged from the pipeline, which is why they can be used as evidence that it works.",
  { x: M, y: 6.5, w: W - 2 * M, h: 0.45, fontSize: 13, italic: true, color: C.accent1, isTextBox: true, margin: 0 });
s.addNotes("I was asked to show that the pipeline is correct, not only that it runs. These three controls are the answer.");

// ═══════════════════════════════════════════════════════════════════════════
// 20 — Limitations
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "TITLEONLY", sectionTitle: "Critical assessment" });
s.addText("Limitations", { placeholder: "title" });
const lims = [
  ["Species", "The only crossed design is murine. The hierarchy observed in mouse liver and adipose tissue does not transfer automatically to human cardiovascular tissue."],
  ["Power", "Five animals per group. No hormone by chromosome interaction survives correction, which bounds detectable effect sizes rather than proving none exist."],
  ["Human identifiability", "In human cohorts chromosome complement and hormonal environment never vary independently, so the decomposition asked for in the specification is not identifiable there."],
  ["Inferred metadata", "Sex is inferred in four of nine datasets. The method is validated where truth exists, but GSE43292 has no XIST probe and is therefore less reliable."],
  ["Model claims", "The graph model reports association, never causation, and VAE counterfactuals are model extrapolations validated against a linear baseline."],
];
lims.forEach((l, i) => {
  const y = 1.5 + i * 1.02;
  card(s, { x: M, y, w: W - 2 * M, h: 0.88, name: `lim-${i}` });
  s.addShape(pres.shapes.OVAL, { x: M + 0.3, y: y + 0.3, w: 0.28, h: 0.28,
    fill: { color: C.accent6 }, line: { color: C.accent6 }, objectName: `lim-dot-${i}` });
  s.addText(l[0], { x: M + 0.78, y: y + 0.1, w: 2.5, h: 0.68, fontSize: 14, bold: true,
    color: C.text1, valign: "middle", margin: 0, isTextBox: true });
  s.addText(l[1], { x: M + 3.3, y: y + 0.1, w: 8.3, h: 0.68, fontSize: 12.5, color: C.accent4,
    valign: "middle", margin: 0, isTextBox: true });
});
s.addText("Stating these limits precisely is what makes the positive results usable.",
  { x: M, y: 6.7, w: W - 2 * M, h: 0.4, fontSize: 13, italic: true, color: C.accent1, isTextBox: true, margin: 0 });
s.addNotes("I would rather present a bounded claim than an impressive one.");

// ═══════════════════════════════════════════════════════════════════════════
// 21 — Conclusion
// ═══════════════════════════════════════════════════════════════════════════
s = pres.addSlide({ masterName: "TITLEONLY", sectionTitle: "Critical assessment" });
s.addText("Conclusion and perspectives", { placeholder: "title" });
card(s, { x: M, y: 1.5, w: 5.9, h: 4.6, name: "achieved" });
s.addText("What was achieved", { x: M + 0.35, y: 1.68, w: 5, h: 0.4, fontSize: 17, bold: true,
  color: C.accent1, margin: 0, isTextBox: true });
s.addText(bullets([
  "A reproducible pipeline integrating 11 datasets and 4 technologies under one schema.",
  "A per-gene decomposition of expression variance into hormonal, gonadal, chromosomal and interaction shares.",
  "An answer to the central question in the only design where it is identifiable: hormone far above gonad, gonad above chromosome, interaction undetectable at this power.",
  "Explainable and validated models, delivered as a dashboard and an interactive application.",
]), { x: M + 0.35, y: 2.15, w: 5.25, h: 3.7, fontSize: 13, color: C.text1, isTextBox: true });

card(s, { x: 7.0, y: 1.5, w: 5.63, h: 4.6, name: "next" });
s.addText("Perspectives", { x: 7.35, y: 1.68, w: 5, h: 0.4, fontSize: 17, bold: true,
  color: C.accent2, margin: 0, isTextBox: true });
s.addText(bullets([
  "Increase power on the interaction term: more animals per group, or pooling several FCG studies.",
  "Extend the crossed design to a cardiovascular tissue, which this study could not cover.",
  "Apply the decomposition to single-cell data, where cell type currently hides inside the residual share.",
  "Test the ranked interaction candidates experimentally, starting with the genes the model scores highest.",
]), { x: 7.35, y: 2.15, w: 5.0, h: 3.7, fontSize: 13, color: C.text1, isTextBox: true });
s.addNotes("The natural next step is experimental: the pipeline produces a ranked candidate list, which is exactly what a wet-lab follow-up needs.");

// ═══════════════════════════════════════════════════════════════════════════
// 22 — Closing
// ═══════════════════════════════════════════════════════════════════════════
pres.addSection({ title: "Closing" });
s = pres.addSlide({ masterName: "CLOSING", sectionTitle: "Closing" });
s.addText("Thank you for your attention", { placeholder: "title" });
s.addText([
  { text: "MAROUANE EL BOUSAIRI", options: { bold: true, fontSize: 17, breakLine: true } },
  { text: "Supervised by Yasmine Chakkor  ·  Master BIAM", options: { fontSize: 14, breakLine: true, paraSpaceAfter: 14 } },
  { text: "I welcome your questions.", options: { fontSize: 15, italic: true } },
], { placeholder: "body" });
s.addText("make all  ·  11 datasets  ·  6 analysis steps  ·  5 integrated tools  ·  45 minutes on a laptop",
  { x: M, y: 6.3, w: W - 2 * M, h: 0.5, fontSize: 12, color: "C9A3B8", isTextBox: true, margin: 0 });
s.addNotes("Thank you. I am happy to take questions, in particular on the interaction term and on why I did not claim more from it.");

// ── Write ──────────────────────────────────────────────────────────────────
(async () => {
  const out = "Sex_Hormones_Chromosomes_Defence.pptx";
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("written:", out);
})();
