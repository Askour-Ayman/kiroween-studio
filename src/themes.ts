export type FontKey = "gothic" | "blackletter" | "spooky" | "engraved" | "serif" | "sans";
export type PropKind = "pumpkin" | "bat" | "candle" | "ghost" | "skull";
export type DecoItem = { kind: PropKind; x: number; y: number; scale: number };
export type DecoMap = Record<string, DecoItem>;

export interface ThemeMeta {
  id: string; name: string; tagline: string; accent: string; glow: string;
  inviteText: string; titleText: string; titleFlicker: string; subtitleText: string;
  footerText: string; footerMuted: string; shadow: string; plaqueBg: string;
  ghostTint: string; pumpkinColor: string; batEye: string; sugarSkull?: boolean;
}
export interface SizePreset { id: string; name: string; dims: string; px: [number, number]; topBias: number }
export interface QrMode { id: string; label: string; caption: string; note: string }
export interface QuickTemplate {
  id: string; name: string; description: string; themeId: string; titleFont: FontKey;
  eventTitle: string; subtitle: string; date: string; time: string; location: string;
  details: string; qrMode: string; qrCaption: string; decorations: DecoMap;
}
export interface StudioCatalog { themes: ThemeMeta[]; templates: QuickTemplate[]; presets: SizePreset[]; qrModes: QrMode[] }

export const FONT_STACKS: Record<FontKey, string> = {
  gothic: "'Pirata One','UnifrakturMaguntia','Metal Mania','Cinzel Decorative','Cinzel',serif",
  blackletter: "'UnifrakturMaguntia','Pirata One','Cinzel Decorative',serif",
  spooky: "'Creepster','Metal Mania','Pirata One','Cinzel Decorative',fantasy,serif",
  engraved: "'Cinzel Decorative','Cinzel','Palatino Linotype',serif",
  serif: "'Cinzel','Palatino Linotype','Times New Roman',serif",
  sans: "'Plus Jakarta Sans','Cinzel',Helvetica,Arial,sans-serif",
};

export const TITLE_FONTS: Array<[FontKey, string]> = [
  ["gothic", "Gothic Pirate (Pirata One)"],
  ["blackletter", "Medieval Blackletter (Unifraktur)"],
  ["spooky", "Spooky Horror (Creepster)"],
  ["engraved", "Engraved Royal (Cinzel Decorative)"],
];

export const FALLBACK_CATALOG: StudioCatalog = {
  themes: [{
    id: "midnight-moon", name: "Midnight Moon", tagline: "Haunted manor under an amber harvest moon",
    accent: "#FF8C38", glow: "#FFB85C", inviteText: "#FFB347", titleText: "#FFF9EE", titleFlicker: "#FFD89E",
    subtitleText: "#F2E6FF", footerText: "#FFFDF8", footerMuted: "#E8DCF5", shadow: "#0B0414",
    plaqueBg: "#0A0412", ghostTint: "#EDE6FF", pumpkinColor: "#FF8C38", batEye: "#FF4D4D",
  }],
  templates: [{
    id: "haunted-manor", name: "Haunted Manor", description: "Victorian manor, amber fireflies & candlelit pumpkins",
    themeId: "midnight-moon", titleFont: "gothic", eventTitle: "HAUNTED MANOR", subtitle: "A NIGHT OF SHADOWS & DELIGHTS",
    date: "October 31, 2026", time: "8:00 PM", location: "Blackwood Manor, 13 Elm Street",
    details: "Velvet & Vintage Attire  •  Midnight Toast", qrMode: "rsvp", qrCaption: "SCAN TO RSVP",
    decorations: {
      pumpkin_left: { kind: "pumpkin", x: 115, y: 636, scale: 1 },
      pumpkin_right: { kind: "pumpkin", x: 424, y: 636, scale: 1 },
      bat_left: { kind: "bat", x: 86, y: 196, scale: 1 },
      bat_right: { kind: "bat", x: 520, y: 214, scale: 1 },
    },
  }],
  presets: [{ id: "portrait-800x1120", name: "Portrait Invitation", dims: "800×1120", px: [800, 1120], topBias: 0.55 }],
  qrModes: [{ id: "rsvp", label: "RSVP Form", caption: "SCAN TO RSVP", note: "Opens your online RSVP page so guests confirm attendance." }],
};

export function getPresetViewBox(p: SizePreset): [number, number, number, number] {
  const aspect = p.px[0] / p.px[1];
  if (aspect < 0.75 - 1e-9) { const vh = 600 / aspect; return [0, -(vh - 800) * p.topBias, 600, vh]; }
  const vw = 800 * aspect;
  return [-(vw - 600) / 2, 0, vw, 800];
}
