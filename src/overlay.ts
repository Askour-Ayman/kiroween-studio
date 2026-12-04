import { checkQrCapacity, generateQrMatrix, qrRuns } from "./qr";
import { SvgNode, nudgeClearOfQr, propShapes } from "./sprites";
import { DecoMap, FONT_STACKS, FontKey, SizePreset, ThemeMeta, getPresetViewBox } from "./themes";
import { appendGuestParam, buildZipBlob, parseGuestCsv, slugifyGuest } from "./zip";

export interface CardState {
  themeId: string; presetId: string; titleFont: FontKey; animated: boolean;
  eyebrow: string; eventTitle: string; subtitle: string; date: string; time: string;
  location: string; guestName: string; details: string; qrEnabled: boolean;
  qrMode: string; qrUrl: string; qrCaption: string; decorations: DecoMap;
}
export interface TextSpec {
  x: number; y: number; text: string; size: number; family: FontKey;
  fill: string; stroke?: string; sw?: number; tracking: number; glow?: boolean; flickerTo?: string;
}

const GF_CSS = "https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700&family=Cinzel:wght@600;700&family=Creepster&family=Metal+Mania&family=Pirata+One&family=Plus+Jakarta+Sans:wght@500;600;700&family=UnifrakturMaguntia&display=swap";
const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const fit = (t: string, fam: FontKey, ideal: number, maxW: number, minS = 10, tr = 0) => {
  const est = Math.max(1, (t || " ").length) * (ideal * (fam === "sans" ? .62 : .68) + tr);
  return est <= maxW ? ideal : Math.max(minS, Math.floor(ideal * (maxW / est) * 2) / 2);
};

export function buildOverlayModel(st: CardState, th: ThemeMeta, preset: SizePreset, perk = "") {
  const vb = getPresetViewBox(preset), [vx0, vy0, vw, vh] = vb, s = th.shadow;
  const mx = st.qrEnabled && checkQrCapacity(st.qrUrl).fits ? generateQrMatrix(st.qrUrl) : null;
  const pl = mx ? { x1: 36, x2: 474, cx: 255, mw: 408 } : { x1: 54, x2: 546, cx: 300, mw: 462 };
  const dt = [st.date.trim(), st.time.trim()].filter(Boolean).join("  •  ") || "October 31  •  7:00 PM";
  const guest = st.guestName.trim() || "Honored Guest";
  const ft: TextSpec[] = [
    { x: pl.cx, y: 0, text: "IN HONOR OF", size: 11, family: "sans", fill: th.inviteText, stroke: s, sw: 2.2, tracking: 2.4 },
    { x: pl.cx, y: 0, text: guest, size: fit(guest, "engraved", 26, pl.mw, 12, 1.5), family: "engraved", fill: th.footerText, stroke: s, sw: 3.2, tracking: 1.5 },
  ];
  if (perk) ft.push({ x: pl.cx, y: 0, text: perk, size: fit(perk, "sans", 11.5, pl.mw, 9, 1.6), family: "sans", fill: th.inviteText, stroke: s, sw: 2.2, tracking: 1.6 });
  if (st.details.trim()) ft.push({ x: pl.cx, y: 0, text: st.details.trim(), size: fit(st.details.trim(), "sans", 12, pl.mw, 9, 1.2), family: "sans", fill: th.footerMuted, stroke: s, sw: 2.2, tracking: 1.2 });
  let fy = 718 - (ft.reduce((a, l) => a + l.size, 0) + 7 * (ft.length - 1)) / 2;
  ft.forEach((l) => { l.y = fy + l.size / 2; fy += l.size + 7; });

  const frameShapes: SvgNode[] = [
    { t: "rect", a: { x: vx0 + 16, y: vy0 + 16, width: vw - 32, height: vh - 32, fill: "none", stroke: th.accent, strokeWidth: 1.5 } },
    { t: "rect", a: { x: vx0 + 22, y: vy0 + 22, width: vw - 44, height: vh - 44, fill: "none", stroke: th.accent, strokeWidth: 1, opacity: .5 } },
    ...[[vx0 + 22, vy0 + 22], [vx0 + vw - 22, vy0 + 22], [vx0 + 22, vy0 + vh - 22], [vx0 + vw - 22, vy0 + vh - 22]]
      .map(([x, y]): SvgNode => ({ t: "poly", a: { points: `${x},${y - 6} ${x + 6},${y} ${x},${y + 6} ${x - 6},${y}`, fill: th.accent } })),
  ];
  const overlayShapes: SvgNode[] = [
    { t: "rect", a: { x: 82, y: 310, width: 436, height: 88, rx: 12, ry: 12, fill: th.plaqueBg, stroke: th.accent, strokeWidth: 1.3, opacity: .8 } },
    { t: "poly", a: { points: "82,348 88,354 82,360 76,354", fill: th.accent } },
    { t: "poly", a: { points: "518,348 524,354 518,360 512,354", fill: th.accent } },
    { t: "line", a: { x1: 150, y1: 356, x2: 450, y2: 356, stroke: th.accent, strokeWidth: 1, opacity: .8 } },
    { t: "rect", a: { x: pl.x1, y: 668, width: pl.x2 - pl.x1, height: 100, rx: 14, ry: 14, fill: th.plaqueBg, stroke: th.accent, strokeWidth: 1.3, opacity: .84 } },
  ];
  if (mx) {
    const c = 64 / mx.length;
    overlayShapes.push(
      { t: "rect", a: { x: 482, y: 668, width: 92, height: 100, rx: 8, ry: 8, fill: "#FFFDF8", stroke: th.accent, strokeWidth: 1.5 } },
      ...qrRuns(mx).map(([r, col, l]): SvgNode => ({ t: "rect", a: { x: +(496 + col * c).toFixed(2), y: +(674 + r * c).toFixed(2), width: +(l * c).toFixed(2), height: +c.toFixed(2), fill: s, shapeRendering: "crispEdges" } })),
      { t: "line", a: { x1: 492, y1: 743, x2: 564, y2: 743, stroke: th.accent, strokeWidth: .8, opacity: .65 } },
    );
  }

  const cap = (st.qrCaption.trim() || "SCAN TO RSVP").toUpperCase();
  const ey = (st.eyebrow.trim() || "YOU ARE CORDIALLY INVITED").toUpperCase();
  const title = st.eventTitle.trim() || "KIROWEEN";
  const sub = (st.subtitle.trim() || "A NIGHT OF HAUNTS & DELIGHTS").toUpperCase();
  const loc = st.location.trim() || "The Old Manor";
  const lines: TextSpec[] = [
    { x: 300, y: 64, text: ey, size: fit(ey, "sans", 13, 490, 9, 3), family: "sans", fill: th.inviteText, stroke: s, sw: 2.4, tracking: 3 },
    { x: 300, y: 246, text: title, size: fit(title, st.titleFont, 60, 505, 18, 2.5), family: st.titleFont, fill: th.titleText, stroke: s, sw: 4.5, tracking: 2.5, glow: true, flickerTo: st.animated ? th.titleFlicker : undefined },
    { x: 300, y: 292, text: sub, size: fit(sub, "sans", 13, 490, 9, 2.6), family: "sans", fill: th.subtitleText, stroke: s, sw: 3, tracking: 2.6 },
    { x: 300, y: 338, text: dt, size: fit(dt, "serif", 22, 392, 11, 1), family: "serif", fill: th.titleText, stroke: s, sw: 3, tracking: 1 },
    { x: 300, y: 377, text: loc, size: fit(loc, "serif", 19, 392, 10, .8), family: "serif", fill: th.inviteText, stroke: s, sw: 2.6, tracking: .8 },
    ...ft,
  ];
  if (mx) lines.push({ x: 528, y: 755.5, text: cap, size: fit(cap, "sans", 7.6, 80, 6, .25), family: "sans", fill: s, tracking: .25 });
  return { vb, frameShapes, overlayShapes, lines };
}

const toXml = ({ t, a }: SvgNode) =>
  `<${t === "ell" ? "ellipse" : t === "poly" ? "polygon" : t} ${Object.entries(a).map(([k, v]) => `${k.replace(/[A-Z]/g, (c) => `-${c.toLowerCase()}`)}="${esc(String(v))}"`).join(" ")}/>`;

let fontsCache: string | null = null;
async function fontCss() {
  if (fontsCache !== null) return fontsCache;
  try {
    const r = await fetch(GF_CSS, { mode: "cors" }); if (!r.ok) return "";
    const css = await r.text(), map = new Map<string, string>();
    await Promise.all([...new Set([...css.matchAll(/url\((https:\/\/[^)]+)\)/g)].map((m) => m[1]))].map(async (u) => {
      try {
        const fr = await fetch(u, { mode: "cors" }); if (!fr.ok) return;
        const b = new Uint8Array(await fr.arrayBuffer()); let s = "";
        for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode(...b.subarray(i, i + 0x8000));
        map.set(u, `data:font/woff2;base64,${btoa(s)}`);
      } catch { /* skip */ }
    }));
    return (fontsCache = css.replace(/https:\/\/[^)]+/g, (u) => map.get(u) || u));
  } catch { return ""; }
}

export function renderCardXmlFromScene(bgXml: string, st: CardState, th: ThemeMeta, preset: SizePreset, inlineCss: string, perk = "") {
  const m = buildOverlayModel(st, th, preset, perk), [vx0, vy0, vw, vh] = m.vb;
  const decos = st.qrEnabled ? nudgeClearOfQr(st.decorations) : st.decorations;
  const textXml = (t: TextSpec) => {
    const disp = t.family !== "serif" && t.family !== "sans";
    const anim = t.flickerTo ? `<animate attributeName="fill" values="${t.fill};${t.flickerTo};${t.fill};${t.flickerTo};${t.fill}" keyTimes="0;0.12;0.45;0.58;1" dur="3.4s" repeatCount="indefinite"/>` : "";
    return `<text x="${t.x}" y="${+(t.y + t.size * .35).toFixed(2)}" text-anchor="middle" font-family="${esc(FONT_STACKS[t.family])}" font-size="${t.size}" font-weight="${disp ? "normal" : "bold"}" fill="${t.fill}" letter-spacing="${t.tracking}"${t.stroke ? ` stroke="${t.stroke}" stroke-width="${t.sw ?? 2}" stroke-linejoin="round" paint-order="stroke"` : ""}${t.glow ? ' filter="url(#title-glow)"' : ""}>${esc(t.text)}${anim}</text>`;
  };
  const body = [...m.frameShapes, ...Object.values(decos).flatMap((d) => propShapes(d.kind, d.x, d.y, d.scale, th)), ...m.overlayShapes].map(toXml).join("") + m.lines.map(textXml).join("");
  const css = `@import url('${GF_CSS}');${inlineCss ? `\n${inlineCss}` : ""}`.replace(/]]>/g, "] ]>");
  return bgXml.replace(/width="[^"]*"\s+height="[^"]*"\s+viewBox="[^"]*"/, `width="${preset.px[0]}" height="${preset.px[1]}" viewBox="${vx0} ${vy0} ${vw} ${vh}"`).replace("</defs>", `<style type="text/css"><![CDATA[\n${css}\n]]></style></defs>`).replace(/<\/svg>\s*$/, `<g id="kiroween-overlay">${body}</g></svg>`);
}

const fetchBg = async (id: string, peak: boolean) => { const r = await fetch(`/scenes/${id}${peak ? "-peak.svg" : ".svg"}`); if (!r.ok) throw new Error(`Missing scene ${id}`); return r.text(); };
async function toPng(xml: string, w: number, h: number) {
  const u = URL.createObjectURL(new Blob([xml], { type: "image/svg+xml;charset=utf-8" }));
  try {
    const img = await new Promise<HTMLImageElement>((res, rej) => { const el = new Image(); el.onload = () => res(el); el.onerror = () => rej(new Error("SVG rasterization failed")); el.src = u; });
    const cv = Object.assign(document.createElement("canvas"), { width: w, height: h }); cv.getContext("2d")!.drawImage(img, 0, 0, w, h);
    return await new Promise<Blob>((res, rej) => cv.toBlob((b) => (b ? res(b) : rej(new Error("PNG failed"))), "image/png"));
  } finally { URL.revokeObjectURL(u); }
}

export async function exportCardFile(st: CardState, th: ThemeMeta, preset: SizePreset, kind: "svg" | "png") {
  const svg = renderCardXmlFromScene(await fetchBg(th.id, kind === "png" || !st.animated), { ...st, animated: kind === "svg" && st.animated }, th, preset, kind === "png" ? await fontCss() : "");
  const slug = (st.eventTitle || "kiroween").toLowerCase().replace(/[^a-z0-9]+/g, "-") || "kiroween";
  return kind === "svg" ? { blob: new Blob([svg], { type: "image/svg+xml;charset=utf-8" }), filename: `${slug}-${th.id}.svg` } : { blob: await toPng(svg, preset.px[0], preset.px[1]), filename: `${slug}-${th.id}.png` };
}

export async function generateBatchZip(csvText: string, st: CardState, th: ThemeMeta, preset: SizePreset, includePng: boolean) {
  const guests = parseGuestCsv(csvText); if (!guests.length) throw new Error("Add at least one guest row to generate a batch ZIP.");
  const enc = new TextEncoder(), entries: Array<{ name: string; data: Uint8Array }> = [], manifest: Array<Record<string, string>> = [];
  const [liveBg, peakBg, fonts] = await Promise.all([fetchBg(th.id, !st.animated), includePng ? fetchBg(th.id, true) : "", includePng ? fontCss() : ""]);
  for (let i = 0; i < guests.length; i++) {
    const g = guests[i], slug = `${String(i + 1).padStart(3, "0")}_${slugifyGuest(g.guestName)}`, qrUrl = st.qrEnabled && st.qrUrl.trim() ? appendGuestParam(st.qrUrl, g.guestName) : "";
    const perk = [g.table, g.plusOne].filter(Boolean).map((s) => s.toUpperCase()).join("  •  ");
    const row = { ...st, guestName: g.guestName, details: g.dressCode ? `DRESS CODE: ${g.dressCode}` : st.details, qrUrl: qrUrl || st.qrUrl };
    entries.push({ name: `svg/${slug}.svg`, data: enc.encode(renderCardXmlFromScene(liveBg, row, th, preset, "", perk)) });
    if (includePng) entries.push({ name: `png/${slug}.png`, data: new Uint8Array(await (await toPng(renderCardXmlFromScene(peakBg, { ...row, animated: false }, th, preset, fonts, perk), preset.px[0], preset.px[1])).arrayBuffer()) });
    manifest.push({ file: `svg/${slug}.svg`, guest: g.guestName, qr_url: qrUrl });
  }
  entries.push({ name: "manifest.json", data: enc.encode(JSON.stringify({ theme: th.name, preset: preset.name, guests: manifest }, null, 2)) });
  return { blob: buildZipBlob(entries), count: guests.length };
}
