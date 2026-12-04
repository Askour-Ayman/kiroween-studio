const E = new Uint16Array(512), L = new Uint16Array(256);
for (let i = 0, x = 1; i < 255; i++) { E[i] = x; L[x] = i; x <<= 1; if (x & 256) x ^= 285; }
for (let i = 255; i < 512; i++) E[i] = E[i - 255];
const mul = (a: number, b: number) => (a && b ? E[L[a] + L[b]] : 0);

function rs(d: number[], len: number) {
  let p = [1];
  for (let i = 0; i < len; i++) {
    const n = new Array(p.length + 1).fill(0);
    for (let j = 0; j < p.length; j++) { n[j] ^= p[j]; n[j + 1] ^= mul(p[j], E[i]); }
    p = n;
  }
  const r = [...d, ...new Array(len).fill(0)];
  for (let i = 0; i < d.length; i++) if (r[i]) for (let j = 1; j < p.length; j++) r[i + j] ^= mul(p[j], r[i]);
  return r.slice(d.length);
}

type Spec = [number, number, Array<[number, number]>, number[]];
const SPECS: Spec[] = [
  [1, 7, [[1, 19]], []], [2, 10, [[1, 34]], [6, 18]], [3, 15, [[1, 55]], [6, 22]],
  [4, 20, [[1, 80]], [6, 26]], [5, 26, [[1, 108]], [6, 30]], [6, 18, [[2, 68]], [6, 34]],
  [7, 20, [[2, 78]], [6, 22, 38]], [8, 24, [[2, 97]], [6, 24, 42]],
  [9, 30, [[2, 116]], [6, 26, 46]], [10, 18, [[2, 68], [2, 69]], [6, 28, 50]],
];
export const QR_MAX_BYTES = 271;
const FMT = [0x77c4, 0x72f3, 0x7daa, 0x789d, 0x662f, 0x6318, 0x6c41, 0x6976];
const VER: Record<number, number> = { 7: 0x07c94, 8: 0x085bc, 9: 0x09a99, 10: 0x0a4d3 };
const MASKS: Array<(r: number, c: number) => boolean> = [
  (r, c) => !((r + c) % 2), (r) => !(r % 2), (_r, c) => !(c % 3), (r, c) => !((r + c) % 3),
  (r, c) => !(((r >> 1) + ((c / 3) | 0)) % 2), (r, c) => !((r * c) % 2 + (r * c) % 3),
  (r, c) => !(((r * c) % 2 + (r * c) % 3) % 2), (r, c) => !(((r + c) % 2 + (r * c) % 3) % 2),
];
const utf8 = new TextEncoder();

export function checkQrCapacity(text: string) {
  const byteLen = utf8.encode((text || "").trim()).length;
  return { fits: byteLen > 0 && byteLen <= QR_MAX_BYTES, byteLen, maxBytes: QR_MAX_BYTES };
}

function penalty(g: boolean[][]) {
  const n = g.length;
  let sc = 0;
  for (const lines of [g, g.map((_, c) => g.map((r) => r[c]))]) {
    for (const ln of lines) {
      let run = 1;
      for (let i = 1; i < n; i++) ln[i] === ln[i - 1] ? (run++, sc += run === 5 ? 3 : run > 5 ? 1 : 0) : (run = 1);
      const s = ln.map((v) => (v ? "1" : "0")).join("");
      for (const p of ["10111010000", "00001011101"]) for (let i = s.indexOf(p); i !== -1; i = s.indexOf(p, i + 1)) sc += 40;
    }
  }
  for (let r = 0; r < n - 1; r++) for (let c = 0; c < n - 1; c++) if (g[r][c] === g[r][c + 1] && g[r][c] === g[r + 1][c] && g[r][c] === g[r + 1][c + 1]) sc += 3;
  const dark = g.reduce((a, r) => a + r.filter(Boolean).length, 0);
  return sc + Math.max(0, Math.ceil(Math.abs(dark * 20 - n * n * 10) / (n * n)) - 1) * 10;
}

export function generateQrMatrix(text: string): boolean[][] | null {
  const clean = (text || "").trim();
  if (!clean) return null;
  const pay = utf8.encode(clean);
  const spec = SPECS.find(([v, , gs]) => pay.length + (v <= 9 ? 2 : 3) <= gs.reduce((a, [c, d]) => a + c * d, 0));
  if (!spec) return null;
  const [v, eccCw, groups, aligns] = spec, cap = groups.reduce((a, [c, d]) => a + c * d, 0);
  const bits: number[] = [], push = (val: number, k: number) => { for (let s = k - 1; s >= 0; s--) bits.push((val >> s) & 1); };
  push(4, 4); push(pay.length, v <= 9 ? 8 : 16); pay.forEach((b) => push(b, 8));
  push(0, Math.min(4, cap * 8 - bits.length)); while (bits.length % 8) bits.push(0);

  const cw: number[] = [];
  for (let i = 0; i < bits.length; i += 8) { let x = 0; for (let b = 0; b < 8; b++) x = (x << 1) | bits[i + b]; cw.push(x); }
  for (let p = 0; cw.length < cap; p++) cw.push(p % 2 ? 0x11 : 0xec);

  const dB: number[][] = [], eB: number[][] = [];
  for (let off = 0, gi = 0; gi < groups.length; gi++) for (let [cnt, len] = groups[gi], i = 0; i < cnt; i++) { const b = cw.slice(off, off + len); off += len; dB.push(b); eB.push(rs(b, eccCw)); }
  const st: number[] = [];
  for (let i = 0; i < Math.max(...dB.map((b) => b.length)); i++) dB.forEach((b) => { if (i < b.length) st.push(b[i]); });
  for (let i = 0; i < eccCw; i++) eB.forEach((b) => st.push(b[i]));
  const all: number[] = []; st.forEach((c) => { for (let s = 7; s >= 0; s--) all.push((c >> s) & 1); });

  const n = 17 + v * 4, mod = Array.from({ length: n }, () => new Array(n).fill(false)), fn = Array.from({ length: n }, () => new Array(n).fill(false));
  const setFn = (r: number, c: number, d: boolean) => { if (r >= 0 && r < n && c >= 0 && c < n) { mod[r][c] = d; fn[r][c] = true; } };
  const fdr = (t: number, l: number) => {
    for (let dr = -1; dr <= 7; dr++) for (let dc = -1; dc <= 7; dc++)
      setFn(t + dr, l + dc, dr >= 0 && dr <= 6 && dc >= 0 && dc <= 6 && (!dr || dr === 6 || !dc || dc === 6 || (dr >= 2 && dr <= 4 && dc >= 2 && dc <= 4)));
  };
  fdr(0, 0); fdr(0, n - 7); fdr(n - 7, 0);
  aligns.forEach((r) => aligns.forEach((c) => { if (!fn[r][c]) for (let dr = -2; dr <= 2; dr++) for (let dc = -2; dc <= 2; dc++) setFn(r + dr, c + dc, Math.max(Math.abs(dr), Math.abs(dc)) !== 1); }));
  for (let i = 8; i < n - 8; i++) { if (!fn[6][i]) setFn(6, i, !(i % 2)); if (!fn[i][6]) setFn(i, 6, !(i % 2)); }
  setFn(n - 8, 8, true);
  for (let i = 0; i < 9; i++) if (i !== 6) fn[8][i] = fn[i][8] = true;
  for (let i = 0; i < 8; i++) { fn[8][n - 1 - i] = true; if (i < 7) fn[n - 1 - i][8] = true; }
  if (v in VER) for (let i = 0; i < 18; i++) { const b = !!((VER[v] >> i) & 1); setFn(n - 11 + (i % 3), (i / 3) | 0, b); setFn((i / 3) | 0, n - 11 + (i % 3), b); }

  for (let idx = 0, up = true, col = n - 1; col > 0; col -= 2, up = !up) {
    if (col === 6) col--;
    for (let s = 0; s < n; s++) {
      const r = up ? n - 1 - s : s;
      for (const dc of [0, -1]) if (!fn[r][col + dc] && idx < all.length) mod[r][col + dc] = !!all[idx++];
    }
  }

  let best: boolean[][] | null = null, bestSc = Infinity;
  for (let m = 0; m < 8; m++) {
    const g = mod.map((row, r) => row.map((val, c) => (!fn[r][c] && MASKS[m](r, c) ? !val : val)));
    const f = FMT[m], bit = (i: number) => !!((f >> i) & 1);
    for (let i = 0; i < 6; i++) g[i][8] = bit(i);
    g[7][8] = bit(6); g[8][8] = bit(7); g[8][7] = bit(8);
    for (let i = 9; i < 15; i++) g[8][14 - i] = bit(i);
    for (let i = 0; i < 8; i++) g[8][n - 1 - i] = bit(i);
    for (let i = 8; i < 15; i++) g[n - 15 + i][8] = bit(i);
    const sc = penalty(g);
    if (sc < bestSc) { bestSc = sc; best = g; }
  }
  return best;
}

export type QrRun = [number, number, number];
export function qrRuns(mx: boolean[][]): QrRun[] {
  const runs: QrRun[] = [];
  mx.forEach((row, r) => { for (let c = 0; c < row.length;) if (row[c]) { const s = c; while (c < row.length && row[c]) c++; runs.push([r, s, c - s]); } else c++; });
  return runs;
}
