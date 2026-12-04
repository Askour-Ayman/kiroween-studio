"""Shared quick-start templates, canvas size presets, prop palette, and QR badge modes."""
from copy import deepcopy

CANVAS_SIZE_PRESETS = (
    {
        "id": "portrait-800x1120",
        "name": "Portrait Invitation",
        "dimensions": "800×1120",
        "px": (800, 1120),
        "top_bias": 0.55,
    },
    {
        "id": "story-1080x1920",
        "name": "Instagram Story",
        "dimensions": "1080×1920",
        "px": (1080, 1920),
        "top_bias": 0.62,
    },
    {
        "id": "square-1080x1080",
        "name": "Square Post",
        "dimensions": "1080×1080",
        "px": (1080, 1080),
        "top_bias": 0.55,
    },
    {
        "id": "landscape-1200x675",
        "name": "Landscape Pass",
        "dimensions": "1200×675",
        "px": (1200, 675),
        "top_bias": 0.55,
    },
)

QR_CARD_MODES = (
    {
        "id": "rsvp",
        "label": "RSVP Form",
        "caption": "SCAN TO RSVP",
        "description": "Opens your online RSVP confirmation page so guests reply in seconds.",
    },
    {
        "id": "pass",
        "label": "Guest Pass",
        "caption": "GUEST PASS",
        "description": "Personal check-in ticket; batch CSV export appends ?guest=Name links.",
    },
    {
        "id": "vip",
        "label": "VIP Entry",
        "caption": "VIP ENTRY",
        "description": "Priority door admission badge for special guests and host tables.",
    },
    {
        "id": "map",
        "label": "Venue Map",
        "caption": "VENUE MAP",
        "description": "Directs guests straight to venue coordinates or parking instructions.",
    },
    {
        "id": "lineup",
        "label": "Party Lineup",
        "caption": "PARTY LINEUP",
        "description": "Shows costume contest times, menu highlights, and evening schedule.",
    },
)

PROP_PALETTE = (
    {"kind": "pumpkin", "label": "+ Pumpkin", "default_x": 300.0, "default_y": 605.0},
    {"kind": "bat", "label": "+ Bat", "default_x": 300.0, "default_y": 205.0},
    {"kind": "candle", "label": "+ Candle", "default_x": 300.0, "default_y": 600.0},
    {"kind": "ghost", "label": "+ Ghost", "default_x": 300.0, "default_y": 540.0},
    {"kind": "skull", "label": "+ Skull", "default_x": 300.0, "default_y": 585.0},
)

QUICK_START_TEMPLATES = (
    {
        "id": "haunted-manor",
        "name": "Haunted Manor",
        "theme": "Midnight Moon",
        "theme_id": "midnight-moon",
        "title_font": "gothic",
        "description": "Victorian manor, amber fireflies & candlelit pumpkins",
        "values": {
            "Event Title": "HAUNTED MANOR",
            "Subtitle": "A NIGHT OF SHADOWS & DELIGHTS",
            "Date": "October 31, 2026",
            "Time": "8:00 PM",
            "Location": "Blackwood Manor, 13 Elm Street",
            "Guest Name": "Honored Guest",
            "Details": "Velvet & Vintage Attire  •  Midnight Toast",
        },
        "qr_mode": "rsvp",
        "qr_caption": "SCAN TO RSVP",
        "decorations": {
            "pumpkin_left": {"kind": "pumpkin", "x": 115.0, "y": 636.0, "scale": 1.0},
            "pumpkin_right": {"kind": "pumpkin", "x": 424.0, "y": 636.0, "scale": 1.0},
            "bat_left": {"kind": "bat", "x": 86.0, "y": 196.0, "scale": 1.0},
            "bat_right": {"kind": "bat", "x": 520.0, "y": 214.0, "scale": 1.0},
        },
    },
    {
        "id": "witchs-potion",
        "name": "Witch's Potion",
        "theme": "Witch's Brew",
        "theme_id": "witch-brew",
        "title_font": "spooky",
        "description": "Emerald forest clearing, flickering candles & brew",
        "values": {
            "Event Title": "WITCH'S POTION",
            "Subtitle": "ELIXIRS, CHARMS & MIDNIGHT BREW",
            "Date": "October 31, 2026",
            "Time": "9:00 PM",
            "Location": "The Mossy Apothecary",
            "Guest Name": "Honored Guest",
            "Details": "Cloaks & Hats Encouraged  •  Cauldron Punch",
        },
        "qr_mode": "pass",
        "qr_caption": "GUEST PASS",
        "decorations": {
            "candle_left": {"kind": "candle", "x": 92.0, "y": 620.0, "scale": 1.05},
            "candle_right": {"kind": "candle", "x": 442.0, "y": 620.0, "scale": 1.05},
            "ghost_top": {"kind": "ghost", "x": 510.0, "y": 205.0, "scale": 0.9},
            "pumpkin_front": {"kind": "pumpkin", "x": 388.0, "y": 638.0, "scale": 0.95},
        },
    },
    {
        "id": "vampire-masquerade",
        "name": "Vampire Masquerade",
        "theme": "Phantom Masquerade",
        "theme_id": "phantom-masquerade",
        "title_font": "engraved",
        "description": "Gilded ballroom, crystal chandelier & velvet curtains",
        "values": {
            "Event Title": "VAMPIRE MASQUERADE",
            "Subtitle": "CANDLELIT WALTZ & CRIMSON MASK",
            "Date": "October 31, 2026",
            "Time": "10:00 PM",
            "Location": "Grand Cathedral Ballroom",
            "Guest Name": "Honored Guest",
            "Details": "Masquerade Mask Required  •  Black Tie",
        },
        "qr_mode": "vip",
        "qr_caption": "VIP ENTRY",
        "decorations": {
            "candle_left": {"kind": "candle", "x": 96.0, "y": 625.0, "scale": 1.1},
            "candle_right": {"kind": "candle", "x": 444.0, "y": 625.0, "scale": 1.1},
            "bat_left": {"kind": "bat", "x": 98.0, "y": 182.0, "scale": 0.95},
            "bat_right": {"kind": "bat", "x": 512.0, "y": 192.0, "scale": 0.95},
        },
    },
    {
        "id": "mad-scientist-lab",
        "name": "Mad Scientist Lab",
        "theme": "Frankenstein Lab",
        "theme_id": "frankenstein-lab",
        "title_font": "blackletter",
        "description": "Stormy spire, Tesla coils & high-voltage lightning",
        "values": {
            "Event Title": "MAD SCIENTIST LAB",
            "Subtitle": "HIGH VOLTAGE EXPERIMENTS & SPIRITS",
            "Date": "October 31, 2026",
            "Time": "8:30 PM",
            "Location": "Tesla Spire Observatory",
            "Guest Name": "Honored Guest",
            "Details": "Lab Coats & Goggles  •  Live Voltage Show",
        },
        "qr_mode": "lineup",
        "qr_caption": "PARTY LINEUP",
        "decorations": {
            "skull_left": {"kind": "skull", "x": 110.0, "y": 628.0, "scale": 1.05},
            "pumpkin_right": {"kind": "pumpkin", "x": 424.0, "y": 632.0, "scale": 0.95},
            "bat_top": {"kind": "bat", "x": 524.0, "y": 212.0, "scale": 1.0},
        },
    },
)


def get_template(template_id):
    """Return a deep copy of a quick-start template by id or name."""
    target = (template_id or "").strip().lower()
    for tpl in QUICK_START_TEMPLATES:
        if tpl["id"] == target or tpl["name"].lower() == target:
            return deepcopy(tpl)
    return deepcopy(QUICK_START_TEMPLATES[0])


def get_size_preset_spec(preset_id):
    """Return a canvas size preset dict by id or name."""
    target = (preset_id or "").strip().lower()
    for spec in CANVAS_SIZE_PRESETS:
        if spec["id"] == target or spec["name"].lower() == target:
            return dict(spec)
    return dict(CANVAS_SIZE_PRESETS[0])


THEME_SLUGS = {
    "Midnight Moon": "midnight-moon",
    "Blood Moon": "blood-moon",
    "Harvest Night": "harvest-night",
    "Witch's Brew": "witch-brew",
    "Frankenstein Lab": "frankenstein-lab",
    "Bone / Día de Muertos": "dia-de-muertos",
    "Haunted Carnival": "haunted-carnival",
    "Phantom Masquerade": "phantom-masquerade",
}


def build_web_catalog():
    """Return the normalized JSON-serializable catalog shared with the web UI."""
    import themes as themes_mod

    themes = []
    for name, th in themes_mod.THEMES.items():
        slug = THEME_SLUGS[name]
        themes.append({
            "id": slug,
            "name": name,
            "tagline": th["tagline"],
            "accent": th["accent"],
            "glow": th["glow"],
            "inviteText": th["invite_text"],
            "titleText": th["title_text"],
            "titleFlicker": th["title_flicker"],
            "subtitleText": th["subtitle_text"],
            "footerText": th["footer_text"],
            "footerMuted": th["footer_muted"],
            "shadow": th["shadow"],
            "plaqueBg": th["plaque_bg"],
            "ghostTint": th["ghost_tint"],
            "pumpkinColor": th.get("pumpkin_color", "#FF8C38"),
            "batEye": th.get("bat_eye", "#FF4D4D"),
            "sugarSkull": th.get("skull_style") == "sugar",
        })
    templates = []
    for tpl in QUICK_START_TEMPLATES:
        v = tpl["values"]
        templates.append({
            "id": tpl["id"],
            "name": tpl["name"],
            "description": tpl["description"],
            "themeId": tpl["theme_id"],
            "titleFont": tpl["title_font"],
            "eventTitle": v["Event Title"],
            "subtitle": v["Subtitle"],
            "date": v["Date"],
            "time": v["Time"],
            "location": v["Location"],
            "details": v["Details"],
            "qrMode": tpl["qr_mode"],
            "qrCaption": tpl["qr_caption"],
            "decorations": deepcopy(tpl["decorations"]),
        })
    presets = [
        {"id": p["id"], "name": p["name"], "dims": p["dimensions"], "px": list(p["px"]), "topBias": p["top_bias"]}
        for p in CANVAS_SIZE_PRESETS
    ]
    qr_modes = [
        {"id": m["id"], "label": m["label"], "caption": m["caption"], "note": m["description"]}
        for m in QR_CARD_MODES
    ]
    return {"themes": themes, "templates": templates, "presets": presets, "qrModes": qr_modes}


def write_web_catalog(path="public/scenes/catalog.json"):
    """Write the normalized catalog JSON for the static web UI."""
    import json
    from pathlib import Path

    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(build_web_catalog(), indent=2), encoding="utf-8")
    return out

