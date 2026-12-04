import { DecoMap, PropKind, ThemeMeta } from "./themes";

export type SvgNode = { t: "ell" | "poly" | "rect" | "line"; a: Record<string, string | number> };
export const PROP_META: Array<{ kind: PropKind; label: string; x: number; y: number; ext: [number, number] }> = [
  { kind: "pumpkin", label: "+ Pumpkin", x: 300, y: 605, ext: [32, 27] },
  { kind: "bat", label: "+ Bat", x: 300, y: 205, ext: [30, 22] },
  { kind: "candle", label: "+ Candle", x: 300, y: 600, ext: [14, 31] },
  { kind: "ghost", label: "+ Ghost", x: 300, y: 540, ext: [22, 30] },
  { kind: "skull", label: "+ Skull", x: 300, y: 585, ext: [21, 24] },
];

export function nudgeClearOfQr(decos: DecoMap): DecoMap {
  const out: DecoMap = {};
  for (const [id, d] of Object.entries(decos)) {
    const [bw, bh] = PROP_META.find((m) => m.kind === d.kind)?.ext ?? [28, 25];
    const [ex, ey] = [bw * d.scale, bh * d.scale];
    let { x, y } = d;
    if (x + ex > 478 && x - ex < 580 && y + ey > 662 && y - ey < 774) {
      x = Math.round(Math.min(x, 470 - ex) * 10) / 10;
      y = Math.round(Math.min(y, 654 - ey) * 10) / 10;
    }
    out[id] = { ...d, x, y };
  }
  return out;
}

const ell = (cx: number, cy: number, rx: number, ry: number, fill: string, extra: Record<string, string | number> = {}): SvgNode =>
  ({ t: "ell", a: { cx, cy, rx, ry, fill, ...extra } });
const poly = (pts: number[][], x: number, y: number, s: number, fill: string, extra: Record<string, string | number> = {}): SvgNode =>
  ({ t: "poly", a: { points: pts.map(([dx, dy]) => `${(x + dx * s).toFixed(1)},${(y + dy * s).toFixed(1)}`).join(" "), fill, ...extra } });

export function propShapes(kind: PropKind, x: number, y: number, s: number, th: ThemeMeta): SvgNode[] {
  if (kind === "pumpkin") return [
    ell(x, y + 2 * s, 34 * s, 22 * s, th.glow, { opacity: 0.14 }),
    ell(x, y, 25 * s, 16 * s, th.pumpkinColor, { stroke: "#1A0B12", strokeWidth: Math.max(1, s) }),
    poly([[-4, -16], [-2, -25], [5, -25], [5, -16]], x, y, s, "#416333"),
    poly([[-11, -2], [-7, -8], [-3, -2]], x, y, s, "#FFF1A8"),
    poly([[3, -2], [7, -8], [11, -2]], x, y, s, "#FFF1A8"),
    poly([[-13, 4], [-7, 9], [-3, 6], [0, 9], [3, 6], [7, 9], [13, 4], [8, 11], [-8, 11]], x, y, s, "#FFF1A8"),
  ];
  if (kind === "bat") return [
    poly([[-27, -10], [-15, -7], [-7, -15], [0, -8], [7, -15], [15, -7], [27, -10], [22, 5], [10, 1], [0, 12], [-10, 1], [-22, 5]], x, y, s, "#09070E"),
    ell(x - 3 * s, y - 2 * s, 1.1 * s, 1.1 * s, th.batEye),
    ell(x + 3 * s, y - 2 * s, 1.1 * s, 1.1 * s, th.batEye),
  ];
  if (kind === "candle") return [
    ell(x, y - 16 * s, 14 * s, 14 * s, "#FFB347", { opacity: 0.24 }),
    { t: "rect", a: { x: x - 5 * s, y: y - 6 * s, width: 10 * s, height: 30 * s, rx: 2, fill: "#EFE7D2", stroke: th.shadow, strokeWidth: 0.8 } },
    poly([[0, -24], [-4, -14], [0, -9], [4, -14]], x, y, s, "#FFB347"),
    poly([[0, -20], [-2, -13], [0, -10], [2, -13]], x, y, s, "#FFF6A3"),
  ];
  if (kind === "ghost") {
    const dome = Array.from({ length: 11 }, (_, i) => { const r = ((180 - i * 18) * Math.PI) / 180; return [18 * Math.cos(r), -4 - 18 * Math.sin(r)]; });
    const hem = [[18, 20], [13.5, 15], [9, 21], [4.5, 15], [0, 21], [-4.5, 15], [-9, 21], [-13.5, 15], [-18, 20]];
    return [
      ell(x, y, 31 * s, 35 * s, th.ghostTint, { opacity: 0.1 }),
      ell(x - 20 * s, y + 6 * s, 4.5 * s, 6.5 * s, th.ghostTint, { opacity: 0.93 }),
      ell(x + 20 * s, y + 6 * s, 4.5 * s, 6.5 * s, th.ghostTint, { opacity: 0.93 }),
      poly([...dome, ...hem], x, y, s, th.ghostTint, { opacity: 0.94 }),
      ell(x - 6 * s, y - 6 * s, 2.6 * s, 3.5 * s, "#160B24"),
      ell(x + 6 * s, y - 6 * s, 2.6 * s, 3.5 * s, "#160B24"),
      ell(x, y + 2 * s, 2.2 * s, 2.8 * s, "#160B24"),
    ];
  }
  const bone = th.sugarSkull ? "#FFF8E7" : "#EFE7D2";
  return [
    ell(x, y, 25 * s, 27 * s, th.accent, { opacity: 0.1 }),
    poly([[-11, 6], [11, 6], [10.5, 19], [-10.5, 19]], x, y, s, bone, { stroke: th.shadow, strokeWidth: 0.8 * s }),
    ell(x, y - 4 * s, 18 * s, 16.5 * s, bone, { stroke: th.shadow, strokeWidth: 0.8 * s }),
    ell(x - 7 * s, y - 3 * s, 4.8 * s, 5.8 * s, "#160B24"),
    ell(x + 7 * s, y - 3 * s, 4.8 * s, 5.8 * s, "#160B24"),
    ell(x - 7 * s, y - 3 * s, 1.5 * s, 1.5 * s, th.accent),
    ell(x + 7 * s, y - 3 * s, 1.5 * s, 1.5 * s, th.accent),
    poly([[0, 2], [-2.6, 9], [2.6, 9]], x, y, s, "#160B24"),
  ];
}
