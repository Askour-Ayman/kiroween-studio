import { ChangeEvent, PointerEvent as ReactPointerEvent, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Download, FileSpreadsheet, Ghost, Info, QrCode, Redo2, RotateCcw, Trash2, Undo2, Upload } from "lucide-react";
import { checkQrCapacity } from "./qr";
import { DecoMap, FALLBACK_CATALOG, FONT_STACKS, PropKind, QuickTemplate, StudioCatalog, TITLE_FONTS } from "./themes";
import { PROP_META, SvgNode, nudgeClearOfQr, propShapes } from "./sprites";
import { CardState, buildOverlayModel, exportCardFile, generateBatchZip } from "./overlay";
import { SAMPLE_GUEST_CSV, parseGuestCsv } from "./zip";

const T0 = FALLBACK_CATALOG.templates[0];
const INIT: CardState = {
  themeId: T0.themeId, presetId: FALLBACK_CATALOG.presets[0].id, titleFont: T0.titleFont, animated: true,
  eyebrow: "YOU ARE CORDIALLY INVITED", eventTitle: T0.eventTitle, subtitle: T0.subtitle, date: T0.date, time: T0.time,
  location: T0.location, guestName: "Honored Guest", details: T0.details, qrEnabled: true, qrMode: T0.qrMode,
  qrUrl: "https://kiroween.example.com/rsvp", qrCaption: T0.qrCaption, decorations: structuredClone(T0.decorations),
};
const FIELDS: Array<[keyof CardState, string, boolean]> = [
  ["eventTitle", "Event Title", true], ["subtitle", "Subtitle", true], ["date", "Date", false],
  ["time", "Time", false], ["location", "Location", true], ["guestName", "Guest Name", true], ["details", "Dress Code / Details", true],
];

const saveBlob = (blob: Blob, name: string) => {
  const u = URL.createObjectURL(blob), a = Object.assign(document.createElement("a"), { href: u, download: name });
  document.body.appendChild(a); a.click(); a.remove(); window.setTimeout(() => URL.revokeObjectURL(u), 1000);
};
const nodeEl = ({ t, a }: SvgNode, k: number) =>
  t === "ell" ? <ellipse key={k} {...(a as object)} /> : t === "poly" ? <polygon key={k} {...(a as object)} /> : t === "line" ? <line key={k} {...(a as object)} /> : <rect key={k} {...(a as object)} />;

export function App() {
  const [cat, setCat] = useState<StudioCatalog>(FALLBACK_CATALOG);
  const [st, setSt] = useState<CardState>(INIT);
  const [past, setPast] = useState<DecoMap[]>([]), [future, setFuture] = useState<DecoMap[]>([]);
  const [sel, setSel] = useState<string | null>(null);
  const [tab, setTab] = useState<"templates" | "design" | "rsvp">("templates");
  const [csv, setCsv] = useState(SAMPLE_GUEST_CSV), [batchPng, setBatchPng] = useState(false);
  const [batchMsg, setBatchMsg] = useState<string | null>(null), [busy, setBusy] = useState<"svg" | "png" | "batch" | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const svgRef = useRef<SVGSVGElement>(null), drag = useRef<{ id: string; dx: number; dy: number; start: DecoMap } | null>(null);

  useEffect(() => {
    fetch("/scenes/catalog.json").then((r) => (r.ok ? r.json() : null)).then((d: StudioCatalog | null) => { if (d?.themes?.length && d?.templates?.length) setCat(d); }).catch(() => {});
  }, []);

  const theme = useMemo(() => cat.themes.find((t) => t.id === st.themeId) ?? cat.themes[0], [cat.themes, st.themeId]);
  const preset = useMemo(() => cat.presets.find((p) => p.id === st.presetId) ?? cat.presets[0], [cat.presets, st.presetId]);
  const model = useMemo(() => buildOverlayModel(st, theme, preset), [st, theme, preset]);
  const qrCheck = useMemo(() => checkQrCapacity(st.qrUrl), [st.qrUrl]);
  const guests = useMemo(() => parseGuestCsv(csv), [csv]);
  const set = <K extends keyof CardState>(k: K, v: CardState[K]) => setSt((p) => ({ ...p, [k]: v }));

  const commitDecos = useCallback((next: DecoMap) => {
    setSt((p) => { setPast((h) => [...h.slice(-29), p.decorations]); setFuture([]); return { ...p, decorations: next }; });
  }, []);
  const undo = useCallback(() => {
    if (!past.length) return;
    const prev = past[past.length - 1]; setPast((h) => h.slice(0, -1));
    setSt((c) => { setFuture((f) => [c.decorations, ...f]); return { ...c, decorations: prev }; });
  }, [past]);
  const redo = useCallback(() => {
    if (!future.length) return;
    const next = future[0]; setFuture((f) => f.slice(1));
    setSt((c) => { setPast((h) => [...h.slice(-29), c.decorations]); return { ...c, decorations: next }; });
  }, [future]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "z") { e.preventDefault(); e.shiftKey ? redo() : undo(); } };
    window.addEventListener("keydown", onKey); return () => window.removeEventListener("keydown", onKey);
  }, [undo, redo]);

  const toPt = (cx: number, cy: number) => {
    const svg = svgRef.current; if (!svg) return { x: 300, y: 400 };
    const pt = svg.createSVGPoint(); pt.x = cx; pt.y = cy;
    const ctm = svg.getScreenCTM(); return ctm ? pt.matrixTransform(ctm.inverse()) : { x: 300, y: 400 };
  };

  const onPropDown = (id: string, e: ReactPointerEvent<SVGGElement>) => {
    e.stopPropagation(); e.preventDefault();
    const d = st.decorations[id]; if (!d) return;
    setSel(id); const p = toPt(e.clientX, e.clientY);
    drag.current = { id, dx: d.x - p.x, dy: d.y - p.y, start: st.decorations };
  };

  useEffect(() => {
    const onMove = (e: PointerEvent) => {
      const dr = drag.current; if (!dr) return;
      const p = toPt(e.clientX, e.clientY), [vx0, vy0, vw, vh] = model.vb;
      const x = Math.round(Math.max(vx0 + 20, Math.min(vx0 + vw - 20, p.x + dr.dx)) * 10) / 10;
      const y = Math.round(Math.max(vy0 + 20, Math.min(vy0 + vh - 20, p.y + dr.dy)) * 10) / 10;
      setSt((prev) => ({ ...prev, decorations: { ...prev.decorations, [dr.id]: { ...prev.decorations[dr.id], x, y } } }));
    };
    const onUp = () => {
      const dr = drag.current; if (!dr) return; drag.current = null;
      setSt((cur) => {
        const a = dr.start[dr.id], b = cur.decorations[dr.id];
        if (a && b && (a.x !== b.x || a.y !== b.y)) { setPast((h) => [...h.slice(-29), dr.start]); setFuture([]); }
        return cur;
      });
    };
    window.addEventListener("pointermove", onMove); window.addEventListener("pointerup", onUp);
    return () => { window.removeEventListener("pointermove", onMove); window.removeEventListener("pointerup", onUp); };
  }, [model.vb]);

  const applyTpl = (t: QuickTemplate) => {
    setPast((h) => [...h.slice(-29), st.decorations]); setFuture([]); setSel(null);
    setSt((p) => ({
      ...p, themeId: t.themeId, titleFont: t.titleFont, eventTitle: t.eventTitle, subtitle: t.subtitle,
      date: t.date, time: t.time, location: t.location, details: t.details, qrMode: t.qrMode, qrCaption: t.qrCaption,
      decorations: structuredClone(t.decorations),
    }));
  };

  const runAction = async (kind: "svg" | "png" | "batch") => {
    setBusy(kind); setErr(null); if (kind === "batch") setBatchMsg(null);
    try {
      if (kind === "batch") {
        const res = await generateBatchZip(csv, st, theme, preset, batchPng);
        saveBlob(res.blob, `kiroween-batch-${theme.id}.zip`);
        setBatchMsg(`Exported ${res.count} personalized invitations.`);
      } else {
        const res = await exportCardFile(st, theme, preset, kind);
        saveBlob(res.blob, res.filename);
      }
    } catch (e) { setErr(e instanceof Error ? e.message : "Export failed"); } finally { setBusy(null); }
  };

  const uploadCsv = async (e: ChangeEvent<HTMLInputElement>) => { const f = e.target.files?.[0]; if (f) { setCsv(await f.text()); e.target.value = ""; } };
  const [vx0, vy0, vw, vh] = model.vb, active = sel ? st.decorations[sel] : null;
  const decos = st.qrEnabled ? nudgeClearOfQr(st.decorations) : st.decorations;

  return (
    <div className="min-h-screen flex flex-col bg-[#0C0B10] text-[#F4F1FA]">
      <header className="h-14 border-b border-white/10 px-4 k-row gap-4 bg-[#110F18]/90 backdrop-blur">
        <div className="flex items-center gap-2.5 shrink-0">
          <span className="w-8 h-8 rounded-lg bg-amber-500/15 border border-amber-400/40 flex items-center justify-center text-amber-300"><Ghost className="w-4 h-4" /></span>
          <span className="font-semibold tracking-tight text-sm sm:text-base whitespace-nowrap">Halloween Studio</span>
        </div>
        <div className="flex items-center gap-2 shrink-0">
          <button type="button" onClick={undo} disabled={!past.length} title="Undo" className="p-1.5 k-chip disabled:opacity-35"><Undo2 className="w-4 h-4" /></button>
          <button type="button" onClick={redo} disabled={!future.length} title="Redo" className="p-1.5 k-chip disabled:opacity-35"><Redo2 className="w-4 h-4" /></button>
          <button type="button" onClick={() => set("animated", !st.animated)} className={`k-btn ${st.animated ? "k-chip-on text-amber-200" : "k-chip"}`}>Motion {st.animated ? "On" : "Peak"}</button>
          <button type="button" disabled={!!busy} onClick={() => runAction("svg")} className="k-chip k-btn disabled:opacity-50"><Download className="w-3.5 h-3.5" /> {busy === "svg" ? "Saving..." : "SVG"}</button>
          <button type="button" disabled={!!busy} onClick={() => runAction("png")} className="k-pri k-btn"><Download className="w-3.5 h-3.5" /> {busy === "png" ? "Rendering..." : "PNG"}</button>
        </div>
      </header>

      {err && <div className="bg-red-950/70 border-b border-red-500/40 px-4 py-2 text-xs text-red-200">{err}</div>}

      <div className="flex-1 grid grid-cols-1 lg:grid-cols-[380px_1fr] min-h-0">
        <aside className="border-b lg:border-b-0 lg:border-r border-white/10 bg-[#110F18] flex flex-col min-h-0">
          <div className="grid grid-cols-3 border-b border-white/10 text-xs font-semibold">
            {([["templates", "Templates"], ["design", "Copy & Props"], ["rsvp", "QR & Batch"]] as const).map(([id, label]) => (
              <button key={id} type="button" onClick={() => setTab(id)} className={tab === id ? "k-tab-on" : "k-tab"}>{label}</button>
            ))}
          </div>

          <div className="p-4 space-y-4 overflow-y-auto flex-1 text-xs">
            {tab === "templates" && (
              <>
                <div>
                  <span className="k-lbl">Quick-Start Templates</span>
                  <div className="grid grid-cols-2 gap-1.5">
                    {cat.templates.map((t) => (
                      <button key={t.id} type="button" onClick={() => applyTpl(t)} className="text-left p-2.5 k-chip hover:border-amber-400/60">
                        <div className="font-semibold text-white truncate">{t.name}</div>
                        <div className="k-sub line-clamp-2 mt-0.5">{t.description}</div>
                      </button>
                    ))}
                  </div>
                </div>
                <div>
                  <span className="k-lbl">Canvas Size Preset</span>
                  <div className="grid grid-cols-2 gap-1.5">
                    {cat.presets.map((p) => (
                      <button key={p.id} type="button" onClick={() => set("presetId", p.id)} className={`text-left px-2.5 py-2 ${p.id === preset.id ? "k-chip-on" : "k-chip"}`}>
                        <div className="font-medium truncate">{p.name}</div>
                        <div className="k-sub font-mono-tabular">{p.dims}</div>
                      </button>
                    ))}
                  </div>
                </div>
                <div>
                  <span className="k-lbl">Atmosphere Theme</span>
                  <div className="grid grid-cols-2 gap-1.5">
                    {cat.themes.map((t) => (
                      <button key={t.id} type="button" onClick={() => set("themeId", t.id)} className={`text-left px-2.5 py-2 flex items-center gap-2 ${t.id === theme.id ? "k-chip-on" : "k-chip"}`}>
                        <span className="w-2.5 h-2.5 rounded-full shrink-0" style={{ background: t.accent }} />
                        <span className="truncate font-medium">{t.name}</span>
                      </button>
                    ))}
                  </div>
                  <p className="mt-1.5 k-sub">{theme.tagline}</p>
                </div>
              </>
            )}

            {tab === "design" && (
              <>
                <label className="block space-y-1">
                  <span className="text-white/70 font-medium">Title Typography</span>
                  <select value={st.titleFont} onChange={(e) => set("titleFont", e.target.value as CardState["titleFont"])} className="k-inp">
                    {TITLE_FONTS.map(([k, l]) => <option key={k} value={k}>{l}</option>)}
                  </select>
                </label>
                <div className="grid grid-cols-2 gap-2">
                  {FIELDS.map(([key, label, full]) => (
                    <label key={key} className={`block space-y-1 ${full ? "col-span-2" : ""}`}>
                      <span className="text-white/70 font-medium">{label}</span>
                      <input className="k-inp" value={String(st[key])} onChange={(e) => set(key, e.target.value)} />
                    </label>
                  ))}
                </div>
                <div className="k-box space-y-2.5">
                  <div className="k-row">
                    <span className="font-semibold text-white">Scene Props (Drag on Canvas)</span>
                    <button type="button" onClick={() => { commitDecos(structuredClone(T0.decorations)); setSel(null); }} className="text-[11px] text-white/65 hover:text-white flex items-center gap-1"><RotateCcw className="w-3 h-3" /> Reset</button>
                  </div>
                  <div className="flex flex-wrap gap-1.5">
                    {PROP_META.map((m) => (
                      <button key={m.kind} type="button" onClick={() => { const id = `${m.kind}_${Date.now().toString(36)}`; commitDecos({ ...st.decorations, [id]: { kind: m.kind as PropKind, x: m.x, y: m.y, scale: 1 } }); setSel(id); }} className="px-2.5 py-1 k-chip">{m.label}</button>
                    ))}
                  </div>
                  {active && sel && (
                    <div className="pt-2 border-t border-white/10 space-y-2">
                      <div className="k-row">
                        <span className="font-medium text-amber-300 capitalize">{active.kind} ({Math.round(active.x)}, {Math.round(active.y)})</span>
                        <button type="button" onClick={() => { const next = { ...st.decorations }; delete next[sel]; commitDecos(next); setSel(null); }} className="text-red-300 hover:text-red-200 flex items-center gap-1"><Trash2 className="w-3.5 h-3.5" /> Remove</button>
                      </div>
                      <label className="flex items-center gap-2">
                        <span className="text-white/65">Scale</span>
                        <input type="range" min="0.6" max="1.6" step="0.05" value={active.scale} onChange={(e) => set("decorations", { ...st.decorations, [sel]: { ...active, scale: parseFloat(e.target.value) } })} className="flex-1 accent-amber-400" />
                        <span className="font-mono-tabular w-9 text-right">{active.scale.toFixed(2)}×</span>
                      </label>
                    </div>
                  )}
                </div>
              </>
            )}

            {tab === "rsvp" && (
              <div className="space-y-3">
                <label className="k-box k-row cursor-pointer">
                  <span className="font-medium flex items-center gap-2"><QrCode className="w-4 h-4 text-amber-400" /> Scannable QR Pass</span>
                  <input type="checkbox" checked={st.qrEnabled} onChange={(e) => set("qrEnabled", e.target.checked)} className="accent-amber-400" />
                </label>
                <label className="block space-y-1">
                  <span className="text-white/70 font-medium">Destination Link ({qrCheck.byteLen}/{qrCheck.maxBytes} bytes)</span>
                  <input className="k-inp" value={st.qrUrl} onChange={(e) => set("qrUrl", e.target.value)} />
                </label>
                {st.qrEnabled && st.qrUrl.includes("example.com") && <p className="text-[11px] rounded-lg border border-amber-400/35 bg-amber-500/10 p-2 text-amber-200">Placeholder `example.com` detected. Replace with your real RSVP link before printing.</p>}
                {st.qrEnabled && !qrCheck.fits && <p className="text-[11px] rounded-lg border border-red-400/40 bg-red-500/10 p-2 text-red-200">URL must be 1–{qrCheck.maxBytes} UTF-8 bytes so the QR code renders.</p>}
                <div>
                  <span className="k-lbl">QR Mode & Badge Label</span>
                  <div className="flex flex-wrap gap-1.5 mb-2">
                    {cat.qrModes.map((m) => (
                      <button key={m.id} type="button" onClick={() => setSt((p) => ({ ...p, qrMode: m.id, qrCaption: m.caption }))} className={`px-2 py-1 ${st.qrMode === m.id ? "k-chip-on text-amber-200" : "k-chip"}`}>{m.label}</button>
                    ))}
                  </div>
                  <input className="k-inp" placeholder="Custom badge text (e.g. VIP ENTRY)" value={st.qrCaption} onChange={(e) => set("qrCaption", e.target.value)} />
                  <p className="mt-1 k-sub">{(cat.qrModes.find((m) => m.id === st.qrMode) ?? cat.qrModes[0]).note}</p>
                </div>
                <div className="k-box space-y-1 text-[11px] text-white/75 leading-relaxed">
                  <div className="font-semibold text-white flex items-center gap-1.5"><Info className="w-3.5 h-3.5 text-amber-300" /> What happens when scanned?</div>
                  <p><strong>RSVP</strong> (<em>Répondez s&apos;il vous plaît</em>) opens your link in the guest&apos;s phone browser to confirm attendance, view directions, or open personalized <code>?guest=Name</code> entry tickets.</p>
                </div>
                <div className="k-box space-y-2">
                  <div className="k-row">
                    <span className="font-semibold text-white flex items-center gap-1.5"><FileSpreadsheet className="w-3.5 h-3.5 text-amber-300" /> Batch CSV to ZIP ({guests.length} guests)</span>
                    <button type="button" onClick={() => setCsv(SAMPLE_GUEST_CSV)} className="text-[11px] text-amber-300 hover:underline">Sample CSV</button>
                  </div>
                  <textarea rows={4} className="k-inp font-mono-tabular text-[11px]" value={csv} onChange={(e) => setCsv(e.target.value)} />
                  <div className="k-row gap-2">
                    <label className="px-2.5 py-1.5 k-chip cursor-pointer flex items-center gap-1.5"><Upload className="w-3.5 h-3.5" /> Upload CSV<input type="file" accept=".csv,text/csv" onChange={uploadCsv} className="hidden" /></label>
                    <label className="flex items-center gap-1.5 text-[11px] text-white/75 cursor-pointer"><input type="checkbox" checked={batchPng} onChange={(e) => setBatchPng(e.target.checked)} className="accent-amber-400" /> Include PNG</label>
                  </div>
                  <button type="button" disabled={!!busy} onClick={() => runAction("batch")} className="w-full py-2 k-pri">{busy === "batch" ? "Building ZIP..." : "Export Batch .ZIP (?guest= Links)"}</button>
                  {batchMsg && <p className="text-[11px] text-emerald-300">{batchMsg}</p>}
                </div>
              </div>
            )}
          </div>
        </aside>

        <main className="studio-artboard-bg p-4 sm:p-6 flex flex-col items-center justify-center overflow-auto" onClick={() => setSel(null)}>
          <div className="mb-2 k-sub font-mono-tabular">{preset.name} · {preset.dims} · Drag props directly on canvas</div>
          <div className="relative w-full max-h-[76vh] rounded-2xl overflow-hidden shadow-2xl ring-1 ring-white/15 bg-[#0c0814]" style={{ aspectRatio: `${preset.px[0]} / ${preset.px[1]}`, maxWidth: preset.px[0] > preset.px[1] ? "760px" : preset.px[0] === preset.px[1] ? "560px" : preset.id.includes("story") ? "360px" : "480px" }}>
            <svg ref={svgRef} viewBox={`${vx0} ${vy0} ${vw} ${vh}`} className="w-full h-full block select-none" role="img" aria-label={`${st.eventTitle} canvas`}>
              <defs><filter id="title-glow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="4" floodColor={theme.glow} floodOpacity="0.55" /></filter></defs>
              <image href={`/scenes/${theme.id}${st.animated ? ".svg" : "-peak.svg"}`} x={-440} y={-220} width={1480} height={1160} preserveAspectRatio="none" />
              {model.frameShapes.map(nodeEl)}
              {Object.entries(decos).map(([id, d]) => (
                <g key={id} data-prop-id={id} onPointerDown={(e) => onPropDown(id, e)} onClick={(e) => e.stopPropagation()} style={{ cursor: "grab" }}>
                  {sel === id && <circle cx={d.x} cy={d.y} r={34 * d.scale} fill="none" stroke={theme.accent} strokeWidth="1.5" strokeDasharray="4 3" />}
                  {propShapes(d.kind, d.x, d.y, d.scale, theme).map(nodeEl)}
                </g>
              ))}
              {model.overlayShapes.map(nodeEl)}
              {model.lines.map((t, i) => (
                <text key={i} x={t.x} y={t.y + t.size * 0.35} textAnchor="middle" fontFamily={FONT_STACKS[t.family]} fontSize={t.size} fontWeight={t.family !== "serif" && t.family !== "sans" ? "normal" : "bold"} fill={t.fill} letterSpacing={t.tracking} stroke={t.stroke} strokeWidth={t.sw} strokeLinejoin="round" paintOrder="stroke" filter={t.glow ? "url(#title-glow)" : undefined}>
                  {t.text}
                  {t.flickerTo && <animate attributeName="fill" values={`${t.fill};${t.flickerTo};${t.fill};${t.flickerTo};${t.fill}`} keyTimes="0;0.12;0.45;0.58;1" dur="3.4s" repeatCount="indefinite" />}
                </text>
              ))}
            </svg>
          </div>
        </main>
      </div>
    </div>
  );
}

export default App;
