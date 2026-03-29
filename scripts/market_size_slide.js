const pptxgen = require("pptxgenjs");

let pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.author = "Jiafu An";
pres.title = "全球市场规模概览";

// Color palette: white background, dark red theme
const BG = "FFFFFF";
const TITLE_COLOR = "8B1A1A";
const BIG_NUM = "8B1A1A";
const BODY_BOLD = "6B1515";
const BODY_LIGHT = "8B6060";
const CARD_BG = "FDF5F5";
const DIVIDER = "D4A0A0";
const ACCENT_GAMBLING = "C0392B";
const ACCENT_DERIV = "A93226";
const ACCENT_MEDIA = "922B21";
const BADGE_BG = "F9E0E0";
const BADGE_TEXT = "8B1A1A";
const HIGHLIGHT = "C0392B";
const SOURCE_COLOR = "B08080";
const FOOTER_COLOR = "A08080";

let slide = pres.addSlide();

slide.background = { color: BG };

// === TITLE ===
slide.addText("全球市场规模概览", {
  x: 0.6, y: 0.25, w: 8.8, h: 0.55,
  fontSize: 28, fontFace: "Georgia", color: TITLE_COLOR,
  bold: true, margin: 0
});

slide.addText("市场规模与增长趋势  |  2024-2025年估算数据", {
  x: 0.6, y: 0.75, w: 8.8, h: 0.3,
  fontSize: 11, fontFace: "Calibri", color: BODY_LIGHT,
  margin: 0
});

slide.addShape(pres.shapes.LINE, {
  x: 0.6, y: 1.15, w: 8.8, h: 0,
  line: { color: DIVIDER, width: 1 }
});

// ============================================================
// COLUMN 1: GAMBLING — $540-580B = 5,400-5,800亿美元
// ============================================================
const col1X = 0.6;
const colW = 2.75;
const cardY = 1.35;
const cardH = 3.85;

slide.addShape(pres.shapes.RECTANGLE, {
  x: col1X, y: cardY, w: colW, h: cardH,
  fill: { color: CARD_BG },
  shadow: { type: "outer", blur: 6, offset: 2, angle: 135, color: "000000", opacity: 0.08 }
});

slide.addShape(pres.shapes.RECTANGLE, {
  x: col1X, y: cardY, w: colW, h: 0.06,
  fill: { color: ACCENT_GAMBLING }
});

slide.addText("🎰", {
  x: col1X + 0.2, y: cardY + 0.2, w: 0.5, h: 0.45,
  fontSize: 22, margin: 0
});

slide.addText("全球博彩市场", {
  x: col1X + 0.65, y: cardY + 0.22, w: 1.9, h: 0.4,
  fontSize: 14, fontFace: "Georgia", color: ACCENT_GAMBLING,
  bold: true, margin: 0
});

// Big number: $540-580B
slide.addText("~$5,500亿", {
  x: col1X + 0.2, y: cardY + 0.7, w: 2.35, h: 0.55,
  fontSize: 34, fontFace: "Georgia", color: BIG_NUM,
  bold: true, margin: 0
});

// CAGR badge
slide.addShape(pres.shapes.RECTANGLE, {
  x: col1X + 0.2, y: cardY + 1.3, w: 1.2, h: 0.28,
  fill: { color: BADGE_BG }
});
slide.addText("年复合增长 4-5%", {
  x: col1X + 0.2, y: cardY + 1.3, w: 1.2, h: 0.28,
  fontSize: 8.5, fontFace: "Calibri", color: BADGE_TEXT,
  bold: true, align: "center", valign: "middle", margin: 0
});

// Segments (all in 亿美元)
const segments = [
  { name: "彩票", val: "~3,400-3,550亿", pct: "最大板块" },
  { name: "赌场", val: "~2,100-3,100亿", pct: "CAGR 6-7%" },
  { name: "体育博彩", val: "~950-1,100亿", pct: "CAGR 8-11%" },
  { name: "在线博彩", val: "~800-1,100亿", pct: "CAGR 8-12% 🔥" }
];

let segY = cardY + 1.8;
segments.forEach((s) => {
  slide.addText(s.name, {
    x: col1X + 0.2, y: segY, w: 2.35, h: 0.22,
    fontSize: 10, fontFace: "Calibri", color: BODY_BOLD,
    bold: true, margin: 0
  });
  slide.addText(`${s.val}（${s.pct}）`, {
    x: col1X + 0.2, y: segY + 0.18, w: 2.35, h: 0.2,
    fontSize: 8.5, fontFace: "Calibri", color: BODY_LIGHT,
    margin: 0
  });
  segY += 0.45;
});

slide.addText("来源：H2GC、Grand View Research、Statista", {
  x: col1X + 0.2, y: cardY + cardH - 0.35, w: 2.35, h: 0.2,
  fontSize: 7, fontFace: "Calibri", color: SOURCE_COLOR, italic: true, margin: 0
});

// ============================================================
// COLUMN 2: DERIVATIVES / PREDICTION MARKETS
// ============================================================
const col2X = 3.6;

slide.addShape(pres.shapes.RECTANGLE, {
  x: col2X, y: cardY, w: colW, h: cardH,
  fill: { color: CARD_BG },
  shadow: { type: "outer", blur: 6, offset: 2, angle: 135, color: "000000", opacity: 0.08 }
});

slide.addShape(pres.shapes.RECTANGLE, {
  x: col2X, y: cardY, w: colW, h: 0.06,
  fill: { color: ACCENT_DERIV }
});

slide.addText("📈", {
  x: col2X + 0.2, y: cardY + 0.2, w: 0.5, h: 0.45,
  fontSize: 22, margin: 0
});

slide.addText("衍生品与预测市场", {
  x: col2X + 0.65, y: cardY + 0.22, w: 1.9, h: 0.4,
  fontSize: 13, fontFace: "Georgia", color: ACCENT_DERIV,
  bold: true, margin: 0
});

// OTC Derivatives: $846 trillion = 846万亿美元
slide.addText("场外衍生品（名义价值）", {
  x: col2X + 0.2, y: cardY + 0.7, w: 2.35, h: 0.22,
  fontSize: 9, fontFace: "Calibri", color: BODY_LIGHT, margin: 0
});
slide.addText("$846万亿", {
  x: col2X + 0.2, y: cardY + 0.88, w: 2.35, h: 0.5,
  fontSize: 30, fontFace: "Georgia", color: BIG_NUM,
  bold: true, margin: 0
});
slide.addText("同比+16%  |  BIS 2025年6月", {
  x: col2X + 0.2, y: cardY + 1.32, w: 2.35, h: 0.2,
  fontSize: 8, fontFace: "Calibri", color: BODY_LIGHT, margin: 0
});

slide.addShape(pres.shapes.LINE, {
  x: col2X + 0.2, y: cardY + 1.6, w: 2.35, h: 0,
  line: { color: DIVIDER, width: 0.5 }
});

// Prediction Markets: $63.5B = 635亿美元
slide.addText("预测市场（2025年交易量）", {
  x: col2X + 0.2, y: cardY + 1.72, w: 2.35, h: 0.22,
  fontSize: 9, fontFace: "Calibri", color: BODY_LIGHT, margin: 0
});
slide.addText("~$635亿", {
  x: col2X + 0.2, y: cardY + 1.9, w: 2.35, h: 0.45,
  fontSize: 28, fontFace: "Georgia", color: ACCENT_DERIV,
  bold: true, margin: 0
});

// Growth badge
slide.addShape(pres.shapes.RECTANGLE, {
  x: col2X + 0.2, y: cardY + 2.38, w: 0.9, h: 0.28,
  fill: { color: BADGE_BG }
});
slide.addText("同比增长4倍", {
  x: col2X + 0.2, y: cardY + 2.38, w: 0.9, h: 0.28,
  fontSize: 8.5, fontFace: "Calibri", color: BADGE_TEXT,
  bold: true, align: "center", valign: "middle", margin: 0
});

// Platform breakdown
const platforms = [
  { name: "Polymarket", val: "~$215亿", share: "~50%" },
  { name: "Kalshi", val: "~$171亿", share: "~40%" },
];

let platY = cardY + 2.82;
platforms.forEach((p) => {
  slide.addText(`${p.name}  ${p.val}（${p.share}）`, {
    x: col2X + 0.2, y: platY, w: 2.35, h: 0.2,
    fontSize: 9, fontFace: "Calibri", color: BODY_BOLD, margin: 0
  });
  platY += 0.25;
});

// 2030 projection: ~$1 trillion/year = ~1万亿美元
slide.addText("2030年预测：年交易量约$1万亿", {
  x: col2X + 0.2, y: platY + 0.08, w: 2.35, h: 0.2,
  fontSize: 9, fontFace: "Calibri", color: HIGHLIGHT,
  bold: true, margin: 0
});

// Binary options: $10-130B = 100-1,300亿
slide.addText("二元期权：约$100-1,300亿（欧盟/英/澳已禁止）", {
  x: col2X + 0.2, y: platY + 0.38, w: 2.35, h: 0.2,
  fontSize: 7.5, fontFace: "Calibri", color: SOURCE_COLOR, italic: true, margin: 0
});

slide.addText("来源：BIS、WFE、CoinDesk、Yahoo Finance", {
  x: col2X + 0.2, y: cardY + cardH - 0.35, w: 2.35, h: 0.2,
  fontSize: 7, fontFace: "Calibri", color: SOURCE_COLOR, italic: true, margin: 0
});

// ============================================================
// COLUMN 3: NEWS MEDIA — $140-165B = 1,400-1,650亿美元
// ============================================================
const col3X = 6.6;

slide.addShape(pres.shapes.RECTANGLE, {
  x: col3X, y: cardY, w: colW, h: cardH,
  fill: { color: CARD_BG },
  shadow: { type: "outer", blur: 6, offset: 2, angle: 135, color: "000000", opacity: 0.08 }
});

slide.addShape(pres.shapes.RECTANGLE, {
  x: col3X, y: cardY, w: colW, h: 0.06,
  fill: { color: ACCENT_MEDIA }
});

slide.addText("📰", {
  x: col3X + 0.2, y: cardY + 0.2, w: 0.5, h: 0.45,
  fontSize: 22, margin: 0
});

slide.addText("全球新闻媒体", {
  x: col3X + 0.65, y: cardY + 0.22, w: 1.9, h: 0.4,
  fontSize: 14, fontFace: "Georgia", color: ACCENT_MEDIA,
  bold: true, margin: 0
});

// Big number: $140-165B
slide.addText("~$1,500亿", {
  x: col3X + 0.2, y: cardY + 0.7, w: 2.35, h: 0.55,
  fontSize: 34, fontFace: "Georgia", color: BIG_NUM,
  bold: true, margin: 0
});

// Context: E&M total $2.9T = 2.9万亿
slide.addText("（娱乐与媒体总产业：$2.9万亿，PwC）", {
  x: col3X + 0.2, y: cardY + 1.2, w: 2.35, h: 0.2,
  fontSize: 8.5, fontFace: "Calibri", color: BODY_LIGHT, margin: 0
});

// Segments (亿美元)
const mediaSegs = [
  { name: "报纸出版", val: "~820-880亿", trend: "下降 -2%/年" },
  { name: "数字新闻", val: "~320-410亿", trend: "增长 +5% 🔥" },
  { name: "电视新闻（估）", val: "~550-750亿", trend: "缓慢增长" },
  { name: "新闻聚合平台", val: "~24亿", trend: "增长 +8-10%" }
];

let mediaY = cardY + 1.55;
mediaSegs.forEach((s) => {
  slide.addText(s.name, {
    x: col3X + 0.2, y: mediaY, w: 2.35, h: 0.22,
    fontSize: 10, fontFace: "Calibri", color: BODY_BOLD,
    bold: true, margin: 0
  });
  slide.addText(`${s.val}（${s.trend}）`, {
    x: col3X + 0.2, y: mediaY + 0.18, w: 2.35, h: 0.2,
    fontSize: 8.5, fontFace: "Calibri", color: BODY_LIGHT,
    margin: 0
  });
  mediaY += 0.45;
});

// Key companies (亿美元)
slide.addText("主要公司（市值）：", {
  x: col3X + 0.2, y: mediaY + 0.05, w: 2.35, h: 0.2,
  fontSize: 8.5, fontFace: "Calibri", color: BODY_BOLD,
  bold: true, margin: 0
});
slide.addText("Thomson Reuters $487亿 | Fox $227亿 | News Corp $150亿 | NYT $131亿", {
  x: col3X + 0.2, y: mediaY + 0.25, w: 2.35, h: 0.3,
  fontSize: 7.5, fontFace: "Calibri", color: BODY_LIGHT, margin: 0
});

slide.addText("来源：PwC、Mordor Intelligence、Statista", {
  x: col3X + 0.2, y: cardY + cardH - 0.35, w: 2.35, h: 0.2,
  fontSize: 7, fontFace: "Calibri", color: SOURCE_COLOR, italic: true, margin: 0
});

// === FOOTER ===
slide.addText("制作：Jiafu An  |  2026年3月  |  数据来自公开研究报告  |  单位：亿美元（除特别标注外）", {
  x: 0.6, y: 5.3, w: 8.8, h: 0.2,
  fontSize: 8, fontFace: "Calibri", color: FOOTER_COLOR, margin: 0
});

pres.writeFile({ fileName: "market_size_overview.pptx" });
