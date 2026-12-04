"""Tkinter desktop UI for Kiroween Halloween Invitation Studio."""
import copy
import json
import math
import random
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from batch_export import (
    SAMPLE_CSV_CONTENT,
    export_batch_to_directory,
    export_batch_to_zip,
)
from qr import check_qr_capacity
from rendering import (
    DEFAULT_LABELS,
    QR_PURPOSE_PRESETS,
    build_scene,
    nudge_clear_of_qr,
    render_png,
    render_svg,
)
from scene import (
    CARD_H,
    CARD_W,
    DEFAULT_PRESET,
    PRESET_BY_NAME,
    PRESETS,
    TITLE_FONT_STYLES,
    eval_anim,
    get_preset,
    slugify,
)
import sprites
from themes import DEFAULT_DECORATIONS, DEFAULT_THEME, THEMES

DEFAULT_VALUES = {
    "Event Title": "KIROWEEN",
    "Subtitle": "A NIGHT OF HAUNTS & DELIGHTS",
    "Date": "October 31, 2026",
    "Time": "7:00 PM",
    "Location": "The Old Manor, 13 Hollow Lane",
    "Guest Name": "Honored Guest",
    "Details": "Costumes Encouraged • Midnight Toast",
}

DEFAULT_EXTRAS = {
    "table": "",
    "plus_one": "",
    "dress_code": "",
}

_TK_FONT_MAP = {
    "gothic": ("Pirata One", "Old English Text MT", "Blackadder ITC", "Palatino Linotype", "Georgia"),
    "blackletter": ("UnifrakturMaguntia", "Old English Text MT", "Blackadder ITC", "Palatino Linotype", "Georgia"),
    "spooky": ("Creepster", "Metal Mania", "Chiller", "Ravie", "Trebuchet MS"),
    "engraved": ("Cinzel Decorative", "Algerian", "Gabriola", "Palatino Linotype", "Georgia"),
    "serif": ("Cinzel", "Gabriola", "Palatino Linotype", "Georgia", "Times New Roman"),
    "sans": ("Plus Jakarta Sans", "Segoe UI", "Inter", "Helvetica", "Arial"),
}


class KiroweenApp:
    """Main Tkinter controller & live Scene canvas renderer."""

    def __init__(self, root):
        self.root = root
        self.root.title("Halloween Studio — Gothic Invitation Maker")
        self.root.geometry("1300x880")
        self.root.minsize(1060, 740)
        self.root.configure(bg="#110C1A")

        self.theme_var = tk.StringVar(value=DEFAULT_THEME)
        self.theme_tagline_var = tk.StringVar(value=THEMES[DEFAULT_THEME].get("tagline", ""))
        self.preset_var = tk.StringVar(value=DEFAULT_PRESET.name)
        self.title_font_var = tk.StringVar(value=list(TITLE_FONT_STYLES.keys())[0])
        self.qr_enabled_var = tk.BooleanVar(value=True)
        self.qr_url_var = tk.StringVar(value="https://kiroween.example.com/rsvp")
        self.qr_purpose_desc_var = tk.StringVar(value=QR_PURPOSE_PRESETS[0][1])
        self.animated_var = tk.BooleanVar(value=True)
        self.status_var = tk.StringVar(value="Ready.")
        self.qr_status_var = tk.StringVar(value="")

        self.field_vars = {k: tk.StringVar(value=v) for k, v in DEFAULT_VALUES.items()}
        self.extra_vars = {k: tk.StringVar(value=v) for k, v in DEFAULT_EXTRAS.items()}
        self.label_vars = {k: tk.StringVar(value=v) for k, v in DEFAULT_LABELS.items()}

        self.decorations = copy.deepcopy(DEFAULT_DECORATIONS)
        self._deco_counter = 1
        self.selected_deco = None
        self._drag_state = None
        self._undo_stack = []
        self._redo_stack = []
        self._canvas_transform = (1.0, 0.0, 0.0)
        self._current_scene = None
        self._start_time = time.monotonic()
        self._anim_job = None
        self._font_cache = {}
        self._qr_warned_long = False

        self._build_styles()
        self._build_layout()
        self._bind_traces()
        self._update_qr_status(auto_disable=False)
        self._redraw_canvas()
        self._schedule_animation()

    def _build_styles(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        bg = "#110C1A"
        panel = "#1A1426"
        card = "#241C35"
        fg = "#F4EEFF"
        muted = "#B6A8D4"
        accent = "#FF8C38"

        style.configure(".", background=panel, foreground=fg, font=("Segoe UI", 9))
        style.configure("TFrame", background=panel)
        style.configure("Bar.TFrame", background="#150F21")
        style.configure("Card.TFrame", background=card, relief="flat")
        style.configure("TLabel", background=panel, foreground=fg)
        style.configure("Bar.TLabel", background="#150F21", foreground=fg)
        style.configure("Muted.TLabel", background=panel, foreground=muted, font=("Segoe UI", 8))
        style.configure("Tagline.TLabel", background="#150F21", foreground="#E7C27D", font=("Segoe UI", 8, "italic"))
        style.configure("Header.TLabel", background=panel, foreground=accent, font=("Segoe UI", 10, "bold"))
        style.configure("CardTitle.TLabel", background=card, foreground="#FFD18C", font=("Segoe UI", 9, "bold"))
        style.configure("CardBody.TLabel", background=card, foreground="#E5DCF7", font=("Segoe UI", 8))
        style.configure("Warn.TLabel", background="#361E16", foreground="#FFD59E", font=("Segoe UI", 8))
        style.configure("TButton", background="#312547", foreground=fg, padding=(9, 5), borderwidth=0)
        style.map("TButton", background=[("active", "#463563")])
        style.configure("Accent.TButton", background=accent, foreground="#140C1C", font=("Segoe UI", 9, "bold"), padding=(11, 5))
        style.map("Accent.TButton", background=[("active", "#FFA25C")])
        style.configure("TCheckbutton", background=panel, foreground=fg)
        style.configure("Bar.TCheckbutton", background="#150F21", foreground=fg)
        style.configure("TNotebook", background=bg, borderwidth=0)
        style.configure("TNotebook.Tab", background="#241D33", foreground=muted, padding=(10, 6))
        style.map("TNotebook.Tab", background=[("selected", panel)], foreground=[("selected", accent)])
        style.configure("TEntry", fieldbackground="#110C1A", foreground=fg, insertcolor=fg)
        style.configure("TCombobox", fieldbackground="#110C1A", foreground=fg, background="#312547")

    def _build_layout(self):
        topbar = ttk.Frame(self.root, style="Bar.TFrame", padding=(14, 9))
        topbar.pack(side=tk.TOP, fill=tk.X)

        brand_col = ttk.Frame(topbar, style="Bar.TFrame")
        brand_col.pack(side=tk.LEFT, padx=(0, 16))
        ttk.Label(brand_col, text="KIROWEEN STUDIO", style="Bar.TLabel",
                  font=("Segoe UI", 12, "bold"), foreground="#FF8C38").pack(anchor="w")
        ttk.Label(brand_col, textvariable=self.theme_tagline_var, style="Tagline.TLabel").pack(anchor="w")

        ttk.Label(topbar, text="Theme:", style="Bar.TLabel").pack(side=tk.LEFT, padx=(0, 4))
        ttk.Combobox(topbar, textvariable=self.theme_var, values=list(THEMES.keys()),
                     state="readonly", width=21).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Label(topbar, text="Size:", style="Bar.TLabel").pack(side=tk.LEFT, padx=(0, 4))
        ttk.Combobox(topbar, textvariable=self.preset_var, values=[p.name for p in PRESETS],
                     state="readonly", width=21).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Checkbutton(topbar, text="Live Motion", variable=self.animated_var,
                        style="Bar.TCheckbutton").pack(side=tk.LEFT, padx=(2, 8))

        ttk.Button(topbar, text="Undo", command=self.undo).pack(side=tk.LEFT, padx=2)
        ttk.Button(topbar, text="Redo", command=self.redo).pack(side=tk.LEFT, padx=2)

        ttk.Button(topbar, text="Export PNG", command=self.export_png).pack(side=tk.RIGHT, padx=2)
        ttk.Button(topbar, text="Export SVG", style="Accent.TButton", command=self.export_svg).pack(side=tk.RIGHT, padx=2)
        ttk.Button(topbar, text="Batch ZIP", command=self.batch_csv_zip_export).pack(side=tk.RIGHT, padx=2)
        ttk.Button(topbar, text="Batch Folder", command=self.batch_csv_export).pack(side=tk.RIGHT, padx=2)

        main = ttk.Frame(self.root, padding=(12, 8))
        main.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        left = ttk.Frame(main, width=410)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 12))
        left.pack_propagate(False)

        nb = ttk.Notebook(left)
        nb.pack(fill=tk.BOTH, expand=True)

        tab_content = ttk.Frame(nb, padding=10)
        tab_qr = ttk.Frame(nb, padding=10)
        tab_decor = ttk.Frame(nb, padding=10)
        tab_labels = ttk.Frame(nb, padding=10)
        nb.add(tab_content, text="Content")
        nb.add(tab_qr, text="QR & RSVP")
        nb.add(tab_decor, text="Decorations")
        nb.add(tab_labels, text="Labels & Batch")

        self._build_content_tab(tab_content)
        self._build_qr_tab(tab_qr)
        self._build_decor_tab(tab_decor)
        self._build_labels_tab(tab_labels)

        right = ttk.Frame(main)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(right, bg="#0D0A14", highlightthickness=1, highlightbackground="#2E2542")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda _e: self._redraw_canvas())
        self.canvas.bind("<ButtonPress-1>", self._on_canvas_press)
        self.canvas.bind("<B1-Motion>", self._on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_canvas_release)
        self.canvas.bind("<MouseWheel>", self._on_canvas_wheel)
        self.canvas.bind("<Button-4>", lambda _e: self._scale_selected(1.08))
        self.canvas.bind("<Button-5>", lambda _e: self._scale_selected(0.92))

        status = ttk.Frame(self.root, padding=(14, 5))
        status.pack(side=tk.BOTTOM, fill=tk.X)
        ttk.Label(status, textvariable=self.status_var, style="Muted.TLabel").pack(side=tk.LEFT)
        ttk.Label(status, text="Drag decorations on canvas • Scroll wheel to resize selected",
                  style="Muted.TLabel").pack(side=tk.RIGHT)

    def _build_content_tab(self, parent):
        ttk.Label(parent, text="Typography & Event Details", style="Header.TLabel").pack(anchor="w", pady=(0, 8))
        frow = ttk.Frame(parent)
        frow.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(frow, text="Title Font", width=13).pack(side=tk.LEFT)
        ttk.Combobox(
            frow,
            textvariable=self.title_font_var,
            values=list(TITLE_FONT_STYLES.keys()),
            state="readonly",
        ).pack(side=tk.RIGHT, fill=tk.X, expand=True)

        for key, var in self.field_vars.items():
            row = ttk.Frame(parent)
            row.pack(fill=tk.X, pady=4)
            ttk.Label(row, text=key, width=13).pack(side=tk.LEFT)
            ttk.Entry(row, textvariable=var).pack(side=tk.RIGHT, fill=tk.X, expand=True)

        ttk.Separator(parent, orient="horizontal").pack(fill=tk.X, pady=12)
        ttk.Label(parent, text="Guest Perks (Single Preview & CSV Defaults)", style="Header.TLabel").pack(anchor="w", pady=(0, 6))
        for label, key in (("Table", "table"), ("Plus-One", "plus_one"), ("Dress Code", "dress_code")):
            row = ttk.Frame(parent)
            row.pack(fill=tk.X, pady=4)
            ttk.Label(row, text=label, width=13).pack(side=tk.LEFT)
            ttk.Entry(row, textvariable=self.extra_vars[key]).pack(side=tk.RIGHT, fill=tk.X, expand=True)

    def _build_qr_tab(self, parent):
        ttk.Label(parent, text="QR Code & RSVP Guide", style="Header.TLabel").pack(anchor="w", pady=(0, 6))
        ttk.Checkbutton(parent, text="Embed Scannable QR Code on Card",
                        variable=self.qr_enabled_var, command=self._on_qr_toggle).pack(anchor="w", pady=(0, 6))

        url_row = ttk.Frame(parent)
        url_row.pack(fill=tk.X, pady=3)
        ttk.Label(url_row, text="Target URL", width=12).pack(side=tk.LEFT)
        ttk.Entry(url_row, textvariable=self.qr_url_var).pack(side=tk.RIGHT, fill=tk.X, expand=True)

        cap_row = ttk.Frame(parent)
        cap_row.pack(fill=tk.X, pady=4)
        ttk.Label(cap_row, text="Badge Caption", width=12).pack(side=tk.LEFT)
        ttk.Entry(cap_row, textvariable=self.label_vars["qr_caption"]).pack(side=tk.RIGHT, fill=tk.X, expand=True)

        preset_bar = ttk.Frame(parent)
        preset_bar.pack(fill=tk.X, pady=(4, 2))
        for idx, (cap, desc) in enumerate(QR_PURPOSE_PRESETS):
            btn = ttk.Button(
                preset_bar,
                text=cap,
                command=lambda c=cap, d=desc: self._select_qr_purpose(c, d),
            )
            btn.grid(row=idx // 2, column=idx % 2, sticky="ew", padx=2, pady=2)
        preset_bar.columnconfigure(0, weight=1)
        preset_bar.columnconfigure(1, weight=1)

        ttk.Label(parent, textvariable=self.qr_purpose_desc_var, style="Muted.TLabel", wraplength=360).pack(anchor="w", pady=(2, 4))
        ttk.Label(parent, textvariable=self.qr_status_var, foreground="#FFB347", wraplength=360).pack(anchor="w", pady=(2, 8))

        self.warn_holder = ttk.Frame(parent)
        self.warn_holder.pack(fill=tk.X, pady=(0, 6))
        self.qr_example_warn = ttk.Label(
            self.warn_holder,
            text="Notice: The default URL uses example.com. Replace it with your real form link (Google Form, Partiful, Luma, etc.) before sending invitations.",
            style="Warn.TLabel",
            padding=(8, 6),
            wraplength=360,
        )
        self._update_example_url_notice()

        rsvp_card = ttk.Frame(parent, style="Card.TFrame", padding=10)
        rsvp_card.pack(fill=tk.X, pady=(4, 6))
        ttk.Label(rsvp_card, text="What does RSVP mean?", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 3))
        ttk.Label(
            rsvp_card,
            text="RSVP comes from the French 'Répondez s'il vous plaît' ('Please respond'). "
                 "On a party invitation, it asks guests to confirm whether they are attending and share headcount or dietary notes.",
            style="CardBody.TLabel",
            wraplength=355,
        ).pack(anchor="w")

        scan_card = ttk.Frame(parent, style="Card.TFrame", padding=10)
        scan_card.pack(fill=tk.X, pady=(2, 4))
        ttk.Label(scan_card, text="What happens when a guest scans the QR?", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 3))
        ttk.Label(
            scan_card,
            text="1. Their phone camera opens your Target URL immediately — no typing required.\n"
                 "2. In Batch CSV/ZIP Export, each card automatically appends ?guest=<name-slug> so your form or check-in page knows which guest scanned.\n"
                 "3. Switch the badge caption anytime to GUEST PASS, VENUE MAP, or PARTY LINEUP.",
            style="CardBody.TLabel",
            wraplength=355,
        ).pack(anchor="w")

    def _select_qr_purpose(self, caption, description):
        self.label_vars["qr_caption"].set(caption)
        self.qr_purpose_desc_var.set(description)

    def _update_example_url_notice(self):
        url = self.qr_url_var.get().lower()
        if hasattr(self, "qr_example_warn"):
            if "example.com" in url:
                self.qr_example_warn.pack(fill=tk.X)
            else:
                self.qr_example_warn.pack_forget()

    def _build_decor_tab(self, parent):
        ttk.Label(parent, text="Add Decorations", style="Header.TLabel").pack(anchor="w", pady=(0, 6))
        grid = ttk.Frame(parent)
        grid.pack(fill=tk.X, pady=(0, 8))
        for idx, kind in enumerate(sprites.DECOR_KINDS):
            btn = ttk.Button(
                grid,
                text=sprites.DECOR_LABELS[kind],
                command=lambda k=kind: self.add_decoration(k),
            )
            btn.grid(row=idx // 2, column=idx % 2, sticky="ew", padx=3, pady=3)
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

        ttk.Separator(parent, orient="horizontal").pack(fill=tk.X, pady=8)
        ttk.Label(parent, text="Placed Items", style="Header.TLabel").pack(anchor="w", pady=(0, 4))

        self.deco_listbox = tk.Listbox(
            parent,
            height=9,
            bg="#110C1A",
            fg="#F4EEFF",
            selectbackground="#FF8C38",
            selectforeground="#140C1C",
            borderwidth=0,
            highlightthickness=1,
            highlightbackground="#332847",
        )
        self.deco_listbox.pack(fill=tk.X, pady=4)
        self.deco_listbox.bind("<<ListboxSelect>>", self._on_deco_select)

        ctrl = ttk.Frame(parent)
        ctrl.pack(fill=tk.X, pady=4)
        ttk.Button(ctrl, text="Scale +", command=lambda: self._scale_selected(1.12)).pack(side=tk.LEFT, padx=2)
        ttk.Button(ctrl, text="Scale -", command=lambda: self._scale_selected(0.88)).pack(side=tk.LEFT, padx=2)
        ttk.Button(ctrl, text="Remove", command=self.remove_selected_decoration).pack(side=tk.LEFT, padx=2)
        ttk.Button(ctrl, text="Reset Defaults", command=self.reset_decorations).pack(side=tk.RIGHT, padx=2)

        self._refresh_deco_list()

    def _build_labels_tab(self, parent):
        ttk.Label(parent, text="Editable Fixed Card Labels", style="Header.TLabel").pack(anchor="w", pady=(0, 6))
        friendly_names = {
            "header": "Top Eyebrow",
            "guest_prefix": "Guest Prefix",
            "table_label": "Table Label",
            "plus_one_text": "Plus-One Label",
            "dress_label": "Dress Label",
            "qr_caption": "QR Caption",
        }
        for key, var in self.label_vars.items():
            row = ttk.Frame(parent)
            row.pack(fill=tk.X, pady=3)
            ttk.Label(row, text=friendly_names.get(key, key), width=14).pack(side=tk.LEFT)
            ttk.Entry(row, textvariable=var).pack(side=tk.RIGHT, fill=tk.X, expand=True)

        ttk.Button(parent, text="Reset Default Labels", command=self._reset_labels).pack(anchor="e", pady=(6, 10))

        ttk.Separator(parent, orient="horizontal").pack(fill=tk.X, pady=8)
        ttk.Label(parent, text="Batch CSV & Templates (JSON)", style="Header.TLabel").pack(anchor="w", pady=(0, 6))
        brow = ttk.Frame(parent)
        brow.pack(fill=tk.X, pady=4)
        ttk.Button(brow, text="Download Sample CSV", command=self.save_sample_csv).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(brow, text="Batch CSV → ZIP", style="Accent.TButton", command=self.batch_csv_zip_export).pack(side=tk.LEFT)

        trow = ttk.Frame(parent)
        trow.pack(fill=tk.X, pady=4)
        ttk.Button(trow, text="Save Template JSON", command=self.save_template).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(trow, text="Load Template JSON", command=self.load_template).pack(side=tk.LEFT)

    def _bind_traces(self):
        self.theme_var.trace_add("write", lambda *_: self._on_theme_change())
        self.preset_var.trace_add("write", lambda *_: self._redraw_canvas())
        self.title_font_var.trace_add("write", lambda *_: self._redraw_canvas())
        self.animated_var.trace_add("write", lambda *_: self._redraw_canvas())
        self.qr_url_var.trace_add("write", lambda *_: self._on_qr_url_change())
        for var in self.field_vars.values():
            var.trace_add("write", lambda *_: self._redraw_canvas())
        for var in self.extra_vars.values():
            var.trace_add("write", lambda *_: self._redraw_canvas())
        for var in self.label_vars.values():
            var.trace_add("write", lambda *_: self._redraw_canvas())

    def _on_theme_change(self):
        th = THEMES.get(self.theme_var.get(), {})
        self.theme_tagline_var.set(th.get("tagline", ""))
        self._redraw_canvas()

    def _push_undo(self):
        self._undo_stack.append(copy.deepcopy(self.decorations))
        if len(self._undo_stack) > 40:
            self._undo_stack.pop(0)
        self._redo_stack.clear()

    def undo(self):
        if not self._undo_stack:
            return
        self._redo_stack.append(copy.deepcopy(self.decorations))
        self.decorations = self._undo_stack.pop()
        self._refresh_deco_list()
        self._redraw_canvas()
        self.status_var.set("Undid decoration change.")

    def redo(self):
        if not self._redo_stack:
            return
        self._undo_stack.append(copy.deepcopy(self.decorations))
        self.decorations = self._redo_stack.pop()
        self._refresh_deco_list()
        self._redraw_canvas()
        self.status_var.set("Redid decoration change.")

    def _reset_labels(self):
        for k, v in DEFAULT_LABELS.items():
            self.label_vars[k].set(v)

    def _on_qr_toggle(self):
        self._update_qr_status(auto_disable=False)
        self._redraw_canvas()

    def _on_qr_url_change(self):
        self._update_qr_status(auto_disable=True)
        self._update_example_url_notice()
        self._redraw_canvas()

    def _update_qr_status(self, auto_disable=True):
        url = self.qr_url_var.get().strip()
        if not url:
            self.qr_status_var.set("QR disabled (URL is empty).")
            return
        fits, byte_len, max_bytes = check_qr_capacity(url)
        if fits:
            self._qr_warned_long = False
            self.qr_status_var.set(f"Valid QR payload ({byte_len}/{max_bytes} bytes).")
        else:
            if auto_disable and self.qr_enabled_var.get():
                self.qr_enabled_var.set(False)
            self.qr_status_var.set(
                f"Warning: URL is {byte_len} bytes (max {max_bytes}). QR auto-disabled to prevent broken scans."
            )
            if not self._qr_warned_long:
                self._qr_warned_long = True
                self.status_var.set(f"QR payload too long ({byte_len}/{max_bytes} bytes) — QR toggled off.")

    def _current_values(self):
        return {k: v.get() for k, v in self.field_vars.items()}

    def _current_extras(self):
        return {k: v.get() for k, v in self.extra_vars.items()}

    def _current_labels(self):
        return {k: v.get() for k, v in self.label_vars.items()}

    def _current_title_family(self):
        return TITLE_FONT_STYLES.get(self.title_font_var.get(), "gothic")

    def _active_qr_url(self):
        if not self.qr_enabled_var.get():
            return None
        url = self.qr_url_var.get().strip()
        fits, _, _ = check_qr_capacity(url)
        return url if fits else None

    def _compose_scene(self, animated=None):
        if animated is None:
            animated = self.animated_var.get()
        return build_scene(
            values=self._current_values(),
            theme_name=self.theme_var.get(),
            decorations=self.decorations,
            qr_url=self._active_qr_url(),
            preset=get_preset(self.preset_var.get()),
            animated=animated,
            extras=self._current_extras(),
            labels=self._current_labels(),
            title_family=self._current_title_family(),
        )

    def _refresh_deco_list(self):
        self.deco_listbox.delete(0, tk.END)
        for name, d in self.decorations.items():
            self.deco_listbox.insert(
                tk.END, f"{name}  ({d['kind']}, x={int(d['x'])}, y={int(d['y'])}, s={d.get('scale', 1.0):.2f})"
            )

    def add_decoration(self, kind):
        self._push_undo()
        sx, sy = sprites.DECOR_SPAWN.get(kind, (300, 560))
        jx = random.uniform(-28, 28)
        jy = random.uniform(-18, 18)
        name = f"{kind}_{self._deco_counter}"
        while name in self.decorations:
            self._deco_counter += 1
            name = f"{kind}_{self._deco_counter}"
        self._deco_counter += 1
        self.decorations[name] = {
            "kind": kind,
            "x": round(sx + jx, 1),
            "y": round(sy + jy, 1),
            "scale": 1.0,
        }
        self.selected_deco = name
        self._refresh_deco_list()
        self._redraw_canvas()
        self.status_var.set(f"Added {kind}.")

    def remove_selected_decoration(self):
        if not self.selected_deco or self.selected_deco not in self.decorations:
            return
        self._push_undo()
        removed = self.selected_deco
        del self.decorations[removed]
        self.selected_deco = None
        self._refresh_deco_list()
        self._redraw_canvas()
        self.status_var.set(f"Removed {removed}.")

    def reset_decorations(self):
        self._push_undo()
        self.decorations = copy.deepcopy(DEFAULT_DECORATIONS)
        self.selected_deco = None
        self._refresh_deco_list()
        self._redraw_canvas()
        self.status_var.set("Reset decorations to defaults.")

    def _on_deco_select(self, _event):
        sel = self.deco_listbox.curselection()
        if not sel:
            return
        keys = list(self.decorations.keys())
        if sel[0] < len(keys):
            self.selected_deco = keys[sel[0]]
            self._redraw_canvas()

    def _scale_selected(self, factor):
        if not self.selected_deco or self.selected_deco not in self.decorations:
            return
        self._push_undo()
        cur = float(self.decorations[self.selected_deco].get("scale", 1.0))
        self.decorations[self.selected_deco]["scale"] = round(max(0.35, min(2.8, cur * factor)), 2)
        self._refresh_deco_list()
        self._redraw_canvas()

    def _screen_to_card(self, sx, sy):
        scale, ox, oy = self._canvas_transform
        return (sx - ox) / scale, (sy - oy) / scale

    def _hit_test(self, cx, cy):
        effective = nudge_clear_of_qr(self.decorations) if self._active_qr_url() else self.decorations
        for name in reversed(list(effective.keys())):
            d = effective[name]
            ex, ey = sprites.decoration_extents(d["kind"], float(d.get("scale", 1.0)))
            if abs(cx - d["x"]) <= ex + 6 and abs(cy - d["y"]) <= ey + 6:
                return name
        return None

    def _on_canvas_press(self, event):
        cx, cy = self._screen_to_card(event.x, event.y)
        hit = self._hit_test(cx, cy)
        self.selected_deco = hit
        if hit:
            self._push_undo()
            d = self.decorations[hit]
            self._drag_state = (hit, cx - d["x"], cy - d["y"])
        else:
            self._drag_state = None
        self._redraw_canvas()

    def _on_canvas_drag(self, event):
        if not self._drag_state:
            return
        name, dx, dy = self._drag_state
        if name not in self.decorations:
            return
        cx, cy = self._screen_to_card(event.x, event.y)
        scene = self._current_scene
        vx0 = scene.vx0 if scene else 0.0
        vy0 = scene.vy0 if scene else 0.0
        vx1 = scene.vx1 if scene else CARD_W
        vy1 = scene.vy1 if scene else CARD_H
        self.decorations[name]["x"] = round(max(vx0 + 16, min(vx1 - 16, cx - dx)), 1)
        self.decorations[name]["y"] = round(max(vy0 + 16, min(vy1 - 16, cy - dy)), 1)
        self._redraw_canvas()

    def _on_canvas_release(self, _event):
        if self._drag_state:
            self._drag_state = None
            self._refresh_deco_list()

    def _on_canvas_wheel(self, event):
        if event.delta > 0:
            self._scale_selected(1.08)
        elif event.delta < 0:
            self._scale_selected(0.92)

    def _get_tk_font(self, family, px):
        size = max(6, int(round(px)))
        key = (family, size)
        if key not in self._font_cache:
            faces = _TK_FONT_MAP.get(family, _TK_FONT_MAP["sans"])
            display_families = {"gothic", "blackletter", "spooky", "engraved"}
            weight = "normal" if family in display_families else "bold"
            try:
                import tkinter.font as tkfont
                available = set(tkfont.families(self.root))
                chosen = next((f for f in faces if f in available), faces[-1])
            except Exception:
                chosen = faces[0]
            self._font_cache[key] = (chosen, size, weight)
        return self._font_cache[key]

    def _redraw_canvas(self):
        scene = self._compose_scene()
        self._current_scene = scene
        cw = max(100, self.canvas.winfo_width())
        ch = max(100, self.canvas.winfo_height())
        pad = 24.0
        scale = min((cw - 2 * pad) / scene.vw, (ch - 2 * pad) / scene.vh)
        ox = (cw - scene.vw * scale) / 2.0 - scene.vx0 * scale
        oy = (ch - scene.vh * scale) / 2.0 - scene.vy0 * scale
        self._canvas_transform = (scale, ox, oy)

        self.canvas.delete("all")
        t = time.monotonic() - self._start_time

        def tx(x):
            return x * scale + ox

        def ty(y):
            return y * scale + oy

        def draw_node(node, dx=0.0, dy=0.0, rot=None, fill_override=None):
            kind = node["k"]
            anim = node.get("anim") if scene.animated else None
            if anim:
                val = eval_anim(anim, t)
                attr = anim["attr"]
                if attr == "opacity" and val <= 0.05:
                    return
                elif attr == "translate":
                    dx += val[0]
                    dy += val[1]
                elif attr == "rotate":
                    rot = (val, anim["center"][0], anim["center"][1])
                elif attr == "fill":
                    fill_override = val

            def xform(x, y):
                px, py = x + dx, y + dy
                if rot is not None:
                    deg, cx, cy = rot
                    rad = math.radians(deg)
                    rx, ry = px - cx, py - cy
                    px = cx + rx * math.cos(rad) - ry * math.sin(rad)
                    py = cy + rx * math.sin(rad) + ry * math.cos(rad)
                return tx(px), ty(py)

            if kind == "g":
                for kid in node["kids"]:
                    draw_node(kid, dx, dy, rot, fill_override)
                return

            if kind == "grad":
                steps = 28
                for i in range(steps):
                    y0 = node["y"] + node["h"] * i / steps
                    y1 = node["y"] + node["h"] * (i + 1) / steps + 0.6
                    col = scene.sky_color((y0 + y1) / 2.0)
                    p0 = xform(node["x"], y0)
                    p1 = xform(node["x"] + node["w"], y1)
                    self.canvas.create_rectangle(p0[0], p0[1], p1[0], p1[1], fill=col, outline="")
                return

            fill = fill_override or node.get("fill") or ""
            outline = node.get("stroke") or ""
            sw = max(1, int(round(node.get("sw", 1.0) * scale))) if outline else 0

            if kind == "poly":
                flat = []
                for px, py in node["pts"]:
                    sx, sy = xform(px, py)
                    flat.extend((sx, sy))
                self.canvas.create_polygon(*flat, fill=fill, outline=outline, width=sw)

            elif kind == "line":
                flat = []
                for px, py in node["pts"]:
                    sx, sy = xform(px, py)
                    flat.extend((sx, sy))
                self.canvas.create_line(
                    *flat,
                    fill=outline or fill,
                    width=max(1, int(round(node.get("sw", 1.0) * scale))),
                    capstyle=tk.ROUND,
                    joinstyle=tk.ROUND,
                )

            elif kind == "rect":
                x0, y0 = xform(node["x"], node["y"])
                x1, y1 = xform(node["x"] + node["w"], node["y"] + node["h"])
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline=outline, width=sw)

            elif kind == "ell":
                x0, y0 = xform(node["cx"] - node["rx"], node["cy"] - node["ry"])
                x1, y1 = xform(node["cx"] + node["rx"], node["cy"] + node["ry"])
                self.canvas.create_oval(x0, y0, x1, y1, fill=fill, outline=outline, width=sw)

            elif kind == "text":
                sx, sy = xform(node["x"], node["y"])
                fnt = self._get_tk_font(node["fam"], node["size"] * scale)
                anchor_map = {"middle": tk.CENTER, "start": tk.W, "end": tk.E}
                anc = anchor_map.get(node.get("anchor", "middle"), tk.CENTER)
                if outline and sw > 0:
                    off = max(1, int(round(sw * 0.45)))
                    for ox_s, oy_s in ((-off, 0), (off, 0), (0, -off), (0, off)):
                        self.canvas.create_text(sx + ox_s, sy + oy_s, text=node["t"], font=fnt, fill=outline, anchor=anc)
                self.canvas.create_text(sx, sy, text=node["t"], font=fnt, fill=fill or "#FFFFFF", anchor=anc)

        for n in scene.nodes:
            draw_node(n)

        if self.selected_deco and self.selected_deco in self.decorations:
            effective = nudge_clear_of_qr(self.decorations) if self._active_qr_url() else self.decorations
            d = effective.get(self.selected_deco, self.decorations[self.selected_deco])
            ex, ey = sprites.decoration_extents(d["kind"], float(d.get("scale", 1.0)))
            x0, y0 = tx(d["x"] - ex - 4), ty(d["y"] - ey - 4)
            x1, y1 = tx(d["x"] + ex + 4), ty(d["y"] + ey + 4)
            self.canvas.create_rectangle(x0, y0, x1, y1, outline="#3DD6FF", width=2, dash=(4, 3))

    def _schedule_animation(self):
        if self._anim_job is not None:
            self.root.after_cancel(self._anim_job)
        if self.animated_var.get():
            self._redraw_canvas()
        self._anim_job = self.root.after(90, self._schedule_animation)

    def export_svg(self):
        guest_slug = slugify(self.field_vars["Guest Name"].get())
        path = filedialog.asksaveasfilename(
            title="Save Animated SVG Invitation",
            defaultextension=".svg",
            initialfile=f"kiroween_{guest_slug}.svg",
            filetypes=[("SVG Vector Image", "*.svg")],
        )
        if not path:
            return
        scene = self._compose_scene(animated=self.animated_var.get())
        Path(path).write_text(render_svg(scene), encoding="utf-8")
        self.status_var.set(f"Exported SVG: {Path(path).name}")

    def export_png(self):
        guest_slug = slugify(self.field_vars["Guest Name"].get())
        path = filedialog.asksaveasfilename(
            title="Save High-Res PNG Invitation",
            defaultextension=".png",
            initialfile=f"kiroween_{guest_slug}.png",
            filetypes=[("PNG Image", "*.png")],
        )
        if not path:
            return
        scene = self._compose_scene(animated=True)
        elapsed = time.monotonic() - self._start_time
        Path(path).write_bytes(render_png(scene, capture_time_sec=elapsed, ensure_peak_flash=True))
        self.status_var.set(f"Exported PNG (with active effects): {Path(path).name}")

    def save_sample_csv(self):
        path = filedialog.asksaveasfilename(
            title="Save Sample Guest List CSV",
            defaultextension=".csv",
            initialfile="kiroween_guests_sample.csv",
            filetypes=[("CSV Files", "*.csv")],
        )
        if not path:
            return
        Path(path).write_text(SAMPLE_CSV_CONTENT, encoding="utf-8")
        self.status_var.set(f"Saved sample CSV: {Path(path).name}")

    def batch_csv_zip_export(self):
        csv_path = filedialog.askopenfilename(
            title="Select Guest List CSV",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        )
        if not csv_path:
            return
        zip_path = filedialog.asksaveasfilename(
            title="Save Batch Invitations ZIP",
            defaultextension=".zip",
            initialfile="kiroween_invitations.zip",
            filetypes=[("ZIP Archive", "*.zip")],
        )
        if not zip_path:
            return
        self._run_batch_job(csv_path, zip_path, as_zip=True)

    def batch_csv_export(self):
        csv_path = filedialog.askopenfilename(
            title="Select Guest List CSV",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        )
        if not csv_path:
            return
        out_dir = filedialog.askdirectory(title="Select Output Folder for Batch Invitations")
        if not out_dir:
            return
        self._run_batch_job(csv_path, out_dir, as_zip=False)

    def _run_batch_job(self, csv_path, target_path, *, as_zip):
        base_values = self._current_values()
        base_extras = self._current_extras()
        labels = self._current_labels()
        theme_name = self.theme_var.get()
        preset = get_preset(self.preset_var.get())
        title_family = self._current_title_family()
        base_qr = self.qr_url_var.get().strip() if self.qr_enabled_var.get() else ""
        animated = self.animated_var.get()
        decorations = copy.deepcopy(self.decorations)

        def worker():
            fn = export_batch_to_zip if as_zip else export_batch_to_directory
            summary = fn(
                csv_path,
                target_path,
                base_values=base_values,
                base_extras=base_extras,
                labels=labels,
                theme_name=theme_name,
                preset=preset,
                title_family=title_family,
                base_qr_url=base_qr,
                animated=animated,
                decorations=decorations,
                include_png=True,
                capture_time_sec=2.4,
            )
            dest_name = Path(summary.output_path).name
            msg = (
                f"Batch exported {summary.total} guests "
                f"({summary.svg_count} SVGs, {summary.png_count} PNGs) to {dest_name}."
            )
            if not summary.png_available:
                msg += " (Install Pillow for PNG export.)"
            if summary.skipped_qr:
                msg += f" ({summary.skipped_qr} QR codes skipped due to URL byte limit.)"
            self.root.after(0, lambda: self.status_var.set(msg))
            self.root.after(0, lambda: messagebox.showinfo("Batch Export Complete", msg))

        self.status_var.set("Running batch CSV export..." + (" (packaging ZIP)" if as_zip else ""))
        threading.Thread(target=worker, daemon=True).start()

    def save_template(self):
        path = filedialog.asksaveasfilename(
            title="Save Template JSON",
            defaultextension=".json",
            initialfile="kiroween_template.json",
            filetypes=[("JSON Template", "*.json")],
        )
        if not path:
            return
        payload = {
            "theme": self.theme_var.get(),
            "preset": self.preset_var.get(),
            "title_font": self.title_font_var.get(),
            "animated": self.animated_var.get(),
            "qr_enabled": self.qr_enabled_var.get(),
            "qr_url": self.qr_url_var.get(),
            "values": self._current_values(),
            "extras": self._current_extras(),
            "labels": self._current_labels(),
            "decorations": self.decorations,
        }
        Path(path).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        self.status_var.set(f"Saved template: {Path(path).name}")

    def load_template(self):
        path = filedialog.askopenfilename(
            title="Load Template JSON",
            filetypes=[("JSON Template", "*.json")],
        )
        if not path:
            return
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        if payload.get("theme") in THEMES:
            self.theme_var.set(payload["theme"])
        if payload.get("preset") in PRESET_BY_NAME:
            self.preset_var.set(payload["preset"])
        if payload.get("title_font") in TITLE_FONT_STYLES:
            self.title_font_var.set(payload["title_font"])
        if "animated" in payload:
            self.animated_var.set(bool(payload["animated"]))
        if "qr_enabled" in payload:
            self.qr_enabled_var.set(bool(payload["qr_enabled"]))
        if "qr_url" in payload:
            self.qr_url_var.set(payload["qr_url"])
        for k, v in (payload.get("values") or {}).items():
            if k in self.field_vars:
                self.field_vars[k].set(v)
        for k, v in (payload.get("extras") or {}).items():
            if k in self.extra_vars:
                self.extra_vars[k].set(v)
        for k, v in (payload.get("labels") or {}).items():
            if k in self.label_vars:
                self.label_vars[k].set(v)
        if isinstance(payload.get("decorations"), dict):
            self._push_undo()
            self.decorations = payload["decorations"]
            self.selected_deco = None
            self._refresh_deco_list()
        self._update_qr_status(auto_disable=False)
        self._redraw_canvas()
        self.status_var.set(f"Loaded template: {Path(path).name}")


def launch():
    root = tk.Tk()
    KiroweenApp(root)
    root.mainloop()
