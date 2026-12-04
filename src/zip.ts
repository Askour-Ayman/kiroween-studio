export interface ZipEntry { name: string; data: Uint8Array }
export interface GuestRow { guestName: string; table: string; plusOne: string; dressCode: string }
export const SAMPLE_GUEST_CSV = "Name,Table,Plus One,Dress Code\nEvelyn Vance,Table 1,+1 Guest,Black & Gold\nMarcus Thorne,Table 2,,Midnight Velvet\nClara Sterling,VIP Box,+1 Guest,Masquerade Mask\nJulian Croft,Table 4,,Victorian Gothic";

const CRC = new Uint32Array(256);
for (let i = 0; i < 256; i++) { let c = i; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; CRC[i] = c >>> 0; }
const crc32 = (b: Uint8Array) => { let c = 0xffffffff; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };

export const slugifyGuest = (v: string) => (v || "").trim().toLowerCase().replace(/[^a-z0-9_-]+/g, "-").replace(/^-+|-+$/g, "") || "guest";
export function appendGuestParam(baseUrl: string, guestName: string) {
  const base = (baseUrl || "").trim(); if (!base) return "";
  const [noHash, hash = ""] = base.split("#", 2);
  const cleaned = noHash.replace(/([?&])guest=[^&]*&?/g, "$1").replace(/[?&]$/, "");
  return `${cleaned}${cleaned.includes("?") ? "&" : "?"}guest=${encodeURIComponent(slugifyGuest(guestName))}${hash ? `#${hash}` : ""}`;
}

export function parseGuestCsv(csvText: string): GuestRow[] {
  const lines = csvText.replace(/^\uFEFF/, "").split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  if (!lines.length) return [];
  const split = (ln: string) => { const out: string[] = []; let cur = "", q = false; for (const ch of ln) ch === '"' ? (q = !q) : ch === "," && !q ? (out.push(cur.trim()), cur = "") : (cur += ch); return [...out, cur.trim()]; };
  const h0 = split(lines[0]).map((h) => h.toLowerCase().replace(/[^a-z0-9]+/g, "_"));
  const hdr = h0.some((h) => ["name", "guest", "guest_name", "full_name"].includes(h));
  const ix = (ks: string[], d: number) => (hdr ? h0.findIndex((h) => ks.includes(h)) : d);
  const [iN, iT, iP, iD] = [ix(["name", "guest", "guest_name", "full_name"], 0), ix(["table", "seating"], 1), ix(["plus_one", "plus1", "companion"], 2), ix(["dress_code", "attire", "details"], 3)];
  return lines.slice(hdr ? 1 : 0).map((ln) => {
    const c = split(ln);
    return { guestName: (iN >= 0 ? c[iN] : c[0]) || "Honored Guest", table: iT >= 0 ? c[iT] || "" : "", plusOne: iP >= 0 ? c[iP] || "" : "", dressCode: iD >= 0 ? c[iD] || "" : "" };
  }).filter((r) => !!r.guestName.trim());
}

export function buildZipBlob(entries: ZipEntry[]) {
  const enc = new TextEncoder(), chunks: Uint8Array[] = [], centrals: Uint8Array[] = [];
  let off = 0;
  for (const e of entries) {
    const nb = enc.encode(e.name), crc = crc32(e.data), sz = e.data.length;
    const lh = new Uint8Array(30 + nb.length), lv = new DataView(lh.buffer);
    lv.setUint32(0, 0x04034b50, true); lv.setUint16(4, 20, true); lv.setUint32(14, crc, true); lv.setUint32(18, sz, true); lv.setUint32(22, sz, true); lv.setUint16(26, nb.length, true);
    lh.set(nb, 30); chunks.push(lh, e.data);
    const ch = new Uint8Array(46 + nb.length), cv = new DataView(ch.buffer);
    cv.setUint32(0, 0x02014b50, true); cv.setUint16(4, 20, true); cv.setUint16(6, 20, true); cv.setUint32(16, crc, true); cv.setUint32(20, sz, true); cv.setUint32(24, sz, true); cv.setUint16(28, nb.length, true); cv.setUint32(42, off, true);
    ch.set(nb, 46); centrals.push(ch); off += lh.length + sz;
  }
  const cSz = centrals.reduce((s, p) => s + p.length, 0), eocd = new Uint8Array(22), ev = new DataView(eocd.buffer);
  ev.setUint32(0, 0x06054b50, true); ev.setUint16(8, entries.length, true); ev.setUint16(10, entries.length, true); ev.setUint32(12, cSz, true); ev.setUint32(16, off, true);
  const all = new Uint8Array(off + cSz + 22); let pos = 0;
  for (const part of [...chunks, ...centrals, eocd]) { all.set(part, pos); pos += part.length; }
  return new Blob([all.buffer], { type: "application/zip" });
}
