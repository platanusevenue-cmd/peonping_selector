#!/usr/bin/env python3
"""
PeonPing Voice Pack Selector  v3.0  [English]
GUI tool to browse, install, and switch PeonPing voice packs.
"""

import sys
import tkinter as tk
from tkinter import ttk, messagebox
import json
import threading
import urllib.request
import urllib.parse
import shutil
import time
import random
import ctypes
import winsound
from pathlib import Path

# ─── Paths ───────────────────────────────────────────────────────────────────
PEON_DIR    = Path.home() / ".claude" / "hooks" / "peon-ping"
PACKS_DIR   = PEON_DIR / "packs"
CONFIG_FILE = PEON_DIR / "config.json"
SCRIPT_DIR  = Path(__file__).parent
CACHE_FILE  = SCRIPT_DIR / ".registry_cache.json"

REGISTRY_URL = "https://peonping.github.io/registry/index.json"
CACHE_TTL    = 1800  # 30 min

SETTINGS_FILE = Path.home() / ".claude" / "settings.json"
HOOK_SCRIPT   = PEON_DIR / "peon_hook.js"
HOOK_EVENTS   = ["SessionStart", "UserPromptSubmit", "Stop", "PostToolUseFailure", "Notification"]

HOOK_JS_CONTENT = r"""#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");
const os = require("os");
const cp = require("child_process");

const EVENT_MAP = {
  SessionStart:       "session.start",
  UserPromptSubmit:   "task.acknowledge",
  Stop:               "task.complete",
  PostToolUseFailure: "task.error",
};

const PEON_DIR    = path.join(os.homedir(), ".claude", "hooks", "peon-ping");
const CONFIG_FILE = path.join(PEON_DIR, "config.json");
const PACKS_DIR   = path.join(PEON_DIR, "packs");

function readJSON(p) {
  try { return JSON.parse(fs.readFileSync(p, "utf8")); }
  catch (e) { return null; }
}

function getSound(packName, category) {
  const manifest = readJSON(path.join(PACKS_DIR, packName, "openpeon.json"));
  if (!manifest) return null;
  const cat = (manifest.categories || {})[category];
  if (!cat || !cat.sounds || !cat.sounds.length) return null;
  const s = cat.sounds[Math.floor(Math.random() * cat.sounds.length)];
  return path.join(PACKS_DIR, packName, s.file);
}

function playAsync(filePath) {
  const ps1 = path.join(os.tmpdir(), "pp_" + Date.now() + ".ps1");
  const ef  = filePath.replace(/\\/g, "\\\\").replace(/"/g, '\\"');
  const ep  = ps1.replace(/\\/g, "\\\\");
  const lines = [
    'Add-Type -TypeDefinition @"',
    "using System.Runtime.InteropServices;",
    "public class MCI {",
    '  [DllImport("winmm.dll", CharSet=CharSet.Unicode)]',
    "  public static extern int mciSendString(string s, System.Text.StringBuilder r, int rl, System.IntPtr h);",
    "}",
    '"@',
    '$f = "' + ef + '"',
    '[MCI]::mciSendString("open `"$f`" alias ppx", $null, 0, [System.IntPtr]::Zero) | Out-Null',
    '[MCI]::mciSendString("play ppx wait", $null, 0, [System.IntPtr]::Zero) | Out-Null',
    '[MCI]::mciSendString("close ppx", $null, 0, [System.IntPtr]::Zero) | Out-Null',
    'Remove-Item -LiteralPath "' + ep + '" -ErrorAction SilentlyContinue',
  ];
  fs.writeFileSync(ps1, lines.join("\r\n"), "utf8");
  const child = cp.spawn("powershell.exe",
    ["-NoProfile", "-NonInteractive", "-WindowStyle", "Hidden", "-File", ps1],
    { detached: true, stdio: "ignore" }
  );
  child.unref();
}

let raw = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", d => { raw += d; });
process.stdin.on("end", () => {
  try {
    const ev   = JSON.parse(raw);
    const name = ev.hook_event_name || ev.event || "";
    let cat    = EVENT_MAP[name];
    if (name === "Notification") {
      const t = (ev.notification_type || "").toLowerCase();
      cat = (t.includes("idle") || t.includes("spam")) ? "user.spam" : "input.required";
    }
    if (!cat) { process.exit(0); return; }
    const cfg  = readJSON(CONFIG_FILE);
    if (!cfg || !cfg.enabled) { process.exit(0); return; }
    const pack = cfg.active_pack || cfg.default_pack;
    if (!pack) { process.exit(0); return; }
    const f = getSound(pack, cat);
    if (!f || !fs.existsSync(f)) { process.exit(0); return; }
    playAsync(f);
  } catch (e) {}
  process.exit(0);
});
"""

# ─── Fonts ───────────────────────────────────────────────────────────────────
F_TITLE  = ("Segoe UI", 17)
F_HEAD   = ("Segoe UI", 11)
F_UI     = ("Segoe UI", 10)
F_SMALL  = ("Segoe UI", 9)
F_MONO   = ("Consolas", 9)
F_EMOJI  = ("Segoe UI Emoji", 10)

# ─── Colors ──────────────────────────────────────────────────────────────────
C = {
    "bg":      "#0d0d1a",
    "bg2":     "#13132a",
    "bg3":     "#1a1a38",
    "bg4":     "#222248",
    "card":    "#17173a",
    "card2":   "#1e1e42",
    "accent":  "#7c6af7",
    "green":   "#3ecf8e",
    "yellow":  "#f5c542",
    "red":     "#e05c5c",
    "cyan":    "#38bdf8",
    "orange":  "#fb923c",
    "text":    "#e8e8f0",
    "dim":     "#5a5a80",
    "dim2":    "#333360",
    "border":  "#20204a",
    "sel":     "#252560",
    "hover":   "#1a1a45",
}

CAT_META = {
    "session.start":    ("🟢", "Session Start",    C["green"]),
    "task.acknowledge": ("👂", "Task Acknowledged", C["cyan"]),
    "task.complete":    ("✅", "Task Complete",     C["green"]),
    "task.error":       ("❌", "Error",             C["red"]),
    "input.required":   ("❓", "Input Required",    C["yellow"]),
    "resource.limit":   ("⚠",  "Resource Limit",   C["orange"]),
    "user.spam":        ("😤", "Spam Input",        C["orange"]),
}


# ══════════════════════════════════════════════════════════════════════════════
#  Audio
# ══════════════════════════════════════════════════════════════════════════════

_mci       = ctypes.windll.winmm.mciSendStringW
_MCI_ALIAS = "pp_sel"
_audio_lock = threading.Lock()
_current_sound_path: str | None = None


def _stop_mci():
    try:
        _mci(f'stop {_MCI_ALIAS}', None, 0, 0)
        _mci(f'close {_MCI_ALIAS}', None, 0, 0)
    except Exception:
        pass


def _play_file_blocking(path: str):
    global _current_sound_path
    with _audio_lock:
        _stop_mci()
        _current_sound_path = path
        try:
            ret = _mci(f'open "{path}" alias {_MCI_ALIAS}', None, 0, 0)
            if ret == 0:
                _mci(f'play {_MCI_ALIAS} wait', None, 0, 0)
                _mci(f'close {_MCI_ALIAS}', None, 0, 0)
        except Exception:
            pass
        _current_sound_path = None


def play_sound(path: str):
    """Play the given file asynchronously."""
    suffix = Path(path).suffix.lower()
    if suffix == ".wav":
        try:
            winsound.PlaySound(
                path,
                winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT,
            )
            return
        except Exception:
            pass
    threading.Thread(target=_play_file_blocking, args=(path,), daemon=True).start()


def play_random(pack_name: str) -> bool:
    sounds_dir = PACKS_DIR / pack_name / "sounds"
    if not sounds_dir.exists():
        return False
    files = (list(sounds_dir.glob("*.wav")) +
             list(sounds_dir.glob("*.mp3")) +
             list(sounds_dir.glob("*.ogg")))
    if not files:
        return False
    play_sound(str(random.choice(files)))
    return True


# ══════════════════════════════════════════════════════════════════════════════
#  Core logic
# ══════════════════════════════════════════════════════════════════════════════

def _http_get(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "PeonPing-Selector/3.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def load_registry(force: bool = False) -> list:
    if not force and CACHE_FILE.exists():
        try:
            d = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
            if time.time() - d.get("_t", 0) < CACHE_TTL:
                return d["packs"]
        except Exception:
            pass
    raw   = _http_get(REGISTRY_URL)
    packs = json.loads(raw.decode("utf-8")).get("packs", [])
    CACHE_FILE.write_text(
        json.dumps({"_t": time.time(), "packs": packs}, ensure_ascii=False),
        encoding="utf-8",
    )
    return packs


def get_installed_packs() -> set:
    if not PACKS_DIR.exists():
        return set()
    return {d.name for d in PACKS_DIR.iterdir()
            if d.is_dir() and (d / "openpeon.json").exists()}


def get_active_pack() -> str | None:
    if not CONFIG_FILE.exists():
        return None
    try:
        cfg = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        return cfg.get("active_pack") or cfg.get("default_pack")
    except Exception:
        return None


def set_active_pack(name: str):
    cfg: dict = {}
    if CONFIG_FILE.exists():
        try:
            cfg = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    cfg["active_pack"] = name
    cfg.pop("default_pack", None)
    if "enabled" not in cfg:
        cfg["enabled"] = True
    CONFIG_FILE.write_text(json.dumps(cfg, indent=4, ensure_ascii=False), encoding="utf-8")


def read_manifest(pack_name: str) -> dict | None:
    p = PACKS_DIR / pack_name / "openpeon.json"
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def count_sounds(manifest: dict) -> int:
    total = 0
    for cat in manifest.get("categories", {}).values():
        total += len(cat.get("sounds", []))
    return total


def _pack_base_url(pack: dict, ref_override: str | None = None) -> str:
    repo = pack["source_repo"]
    ref  = ref_override or pack["source_ref"]
    path = pack.get("source_path", ".").strip("/")
    base = f"https://raw.githubusercontent.com/{repo}/{ref}"
    return f"{base}/{path}" if (path and path != ".") else base


def _ref_candidates(ref: str) -> list[str]:
    """Fallback ref list when the registry ref returns 404."""
    candidates = [ref]
    if ref.startswith("v"):
        candidates.append(ref[1:])
    for b in ("main", "master"):
        if b not in candidates:
            candidates.append(b)
    return candidates


def _enc(p: str) -> str:
    return "/".join(urllib.parse.quote(s, safe="") for s in p.split("/"))


def install_pack(
    pack: dict,
    progress_cb=None,
    status_cb=None,
) -> tuple[bool, str]:
    name     = pack["name"]
    pack_dir = PACKS_DIR / name
    base_url = _pack_base_url(pack)

    if status_cb:
        status_cb("Downloading manifest...")

    manifest   = None
    used_ref   = None
    last_error = None
    for cand_ref in _ref_candidates(pack["source_ref"]):
        base_url = _pack_base_url(pack, ref_override=cand_ref)
        try:
            manifest = json.loads(_http_get(f"{base_url}/openpeon.json"))
            used_ref = cand_ref
            break
        except Exception as e:
            last_error = e
            continue

    if manifest is None:
        return False, f"Failed to download manifest: {last_error}"

    sounds: set[str] = set()
    for cat in manifest.get("categories", {}).values():
        for s in cat.get("sounds", []):
            sounds.add(s["file"])

    total = len(sounds)
    if total == 0:
        return False, "No sound files found."

    base_url = _pack_base_url(pack, ref_override=used_ref)

    for i, sf in enumerate(sorted(sounds)):
        if status_cb:
            status_cb(f"[{i+1}/{total}] {Path(sf).name}")
        if progress_cb:
            progress_cb(i, total)
        url  = f"{base_url}/{_enc(sf)}"
        dest = pack_dir / sf
        try:
            raw = _http_get(url, timeout=30)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
        except Exception as e:
            if pack_dir.exists():
                shutil.rmtree(pack_dir)
            return False, f"File download failed ({Path(sf).name}): {e}"

    (pack_dir / "openpeon.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    if progress_cb:
        progress_cb(total, total)
    return True, f"'{pack.get('display_name', name)}' installed ({total} files)"


def uninstall_pack(name: str) -> tuple[bool, str]:
    d = PACKS_DIR / name
    if d.exists():
        shutil.rmtree(d)
        return True, f"'{name}' removed"
    return False, "Pack directory not found."


def check_hook_installed() -> bool:
    """Return True if peon_hook.js exists and is registered in settings.json."""
    if not HOOK_SCRIPT.exists():
        return False
    if not SETTINGS_FILE.exists():
        return False
    try:
        data  = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        hooks = data.get("hooks", {})
        for groups in hooks.values():
            for group in (groups if isinstance(groups, list) else []):
                for h in group.get("hooks", []):
                    if HOOK_SCRIPT.name in h.get("command", ""):
                        return True
        return False
    except Exception:
        return False


def install_hooks() -> tuple[bool, str]:
    """Write peon_hook.js and register hooks in settings.json."""
    try:
        HOOK_SCRIPT.parent.mkdir(parents=True, exist_ok=True)
        HOOK_SCRIPT.write_text(HOOK_JS_CONTENT, encoding="utf-8")

        data: dict = {}
        if SETTINGS_FILE.exists():
            try:
                data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            except Exception:
                pass

        hooks     = data.setdefault("hooks", {})
        hook_path = str(HOOK_SCRIPT).replace("\\", "/")
        cmd       = f'node "{hook_path}"'

        for event in HOOK_EVENTS:
            ev_list = hooks.setdefault(event, [])
            already = any(
                HOOK_SCRIPT.name in h.get("command", "")
                for group in ev_list
                for h in group.get("hooks", [])
            )
            if not already:
                ev_list.append({"matcher": "", "hooks": [{"type": "command", "command": cmd}]})

        SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
        SETTINGS_FILE.write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return True, "Hooks installed — restart Claude Code to apply"
    except Exception as e:
        return False, f"Hook installation failed: {e}"


def uninstall_hooks() -> tuple[bool, str]:
    """Remove peon_hook.js entries from settings.json and delete the file."""
    try:
        if HOOK_SCRIPT.exists():
            HOOK_SCRIPT.unlink()

        if not SETTINGS_FILE.exists():
            return True, "Hooks removed"

        data  = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        hooks = data.get("hooks", {})

        for event in list(hooks.keys()):
            new_list = []
            for group in hooks[event]:
                new_hooks = [
                    h for h in group.get("hooks", [])
                    if HOOK_SCRIPT.name not in h.get("command", "")
                ]
                if new_hooks:
                    new_list.append({**group, "hooks": new_hooks})
            if new_list:
                hooks[event] = new_list
            else:
                del hooks[event]

        SETTINGS_FILE.write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return True, "Hooks removed"
    except Exception as e:
        return False, f"Hook removal failed: {e}"


# ══════════════════════════════════════════════════════════════════════════════
#  GUI helpers
# ══════════════════════════════════════════════════════════════════════════════

def scrollable(parent, bg=None):
    """Return a (canvas, inner_frame) pair with a vertical scrollbar."""
    bg = bg or C["bg2"]
    sb = ttk.Scrollbar(parent, orient="vertical", style="Vertical.TScrollbar")
    sb.pack(side="right", fill="y")
    cv = tk.Canvas(parent, bg=bg, bd=0, highlightthickness=0, yscrollcommand=sb.set)
    cv.pack(side="left", fill="both", expand=True)
    sb.config(command=cv.yview)
    inner = tk.Frame(cv, bg=bg)
    win   = cv.create_window((0, 0), window=inner, anchor="nw")

    def _resize_inner(e):
        cv.configure(scrollregion=cv.bbox("all"))

    def _resize_canvas(e):
        cv.itemconfig(win, width=e.width)

    inner.bind("<Configure>", _resize_inner)
    cv.bind("<Configure>", _resize_canvas)
    cv.bind("<MouseWheel>", lambda e: cv.yview_scroll(int(-1*(e.delta/120)), "units"))
    return cv, inner


def icon_btn(parent, text, fg, cmd):
    """Small icon button."""
    btn = tk.Label(
        parent, text=text, bg=C["bg3"],
        fg=fg, font=F_EMOJI,
        padx=6, pady=2, cursor="hand2",
    )
    btn.bind("<Button-1>", lambda e: cmd())
    btn.bind("<Enter>", lambda e: btn.config(bg=C["accent"], fg="#fff"))
    btn.bind("<Leave>", lambda e: btn.config(bg=C["bg3"], fg=fg))
    return btn


def action_btn(parent, text, bg, fg, cmd, hover=None):
    """Clickable label button with .disable() / .enable() methods."""
    h = hover or C["accent"]
    btn = tk.Label(
        parent, text=text, bg=bg, fg=fg,
        font=F_UI, padx=14, pady=8, cursor="hand2",
    )
    btn._active = True

    def _click(e):
        if btn._active:
            cmd()

    def _enter(e):
        if btn._active:
            btn.config(bg=h, fg="#fff")

    def _leave(e):
        if btn._active:
            btn.config(bg=bg, fg=fg)
        else:
            btn.config(bg=bg, fg=C["dim2"])

    btn.bind("<Button-1>", _click)
    btn.bind("<Enter>",    _enter)
    btn.bind("<Leave>",    _leave)

    def disable():
        btn._active = False
        btn.config(fg=C["dim2"], cursor="arrow")

    def enable():
        btn._active = True
        btn.config(fg=fg, cursor="hand2", bg=bg)

    btn.disable = disable
    btn.enable  = enable
    return btn


# ══════════════════════════════════════════════════════════════════════════════
#  Main app
# ══════════════════════════════════════════════════════════════════════════════

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PeonPing Voice Pack Selector")
        self.geometry("1140x740")
        self.minsize(900, 560)
        self.configure(bg=C["bg"])

        # Window / taskbar icon
        try:
            _base = Path(sys._MEIPASS) if getattr(sys, "frozen", False) else Path(__file__).parent
            _ico = _base / "favicon.ico"
            if _ico.exists():
                self.iconbitmap(str(_ico))
        except Exception:
            pass

        # State
        self.all_packs:       list        = []
        self.filtered_packs:  list        = []
        self.installed_packs: set         = set()
        self.active_pack:     str | None  = None
        self.selected_pack:   dict | None = None
        self.sound_counts:    dict        = {}
        self.hook_installed:  bool        = False
        self._busy = False

        self._setup_styles()
        self._build_header()
        self._build_body()
        self._build_statusbar()

        self.after(150, self._initial_load)

        # Global mousewheel: scroll the nearest Canvas regardless of which widget has focus
        self.bind_all("<MouseWheel>", self._on_global_scroll)

    # ── Styles ────────────────────────────────────────────────────────────────
    def _setup_styles(self):
        s = ttk.Style(self)
        s.theme_use("default")
        s.configure("Vertical.TScrollbar",
                     gripcount=0, background=C["bg3"],
                     troughcolor=C["bg2"], bordercolor=C["bg2"],
                     arrowcolor=C["dim2"], relief="flat")
        s.configure("Prog.Horizontal.TProgressbar",
                     background=C["accent"], troughcolor=C["bg4"], borderwidth=0)

    # ── Header ────────────────────────────────────────────────────────────────
    def _build_header(self):
        hdr = tk.Frame(self, bg=C["bg2"], height=62)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        tk.Label(hdr, text="  PeonPing Voice Pack Selector",
                 bg=C["bg2"], fg=C["text"], font=("Segoe UI", 14)
                 ).pack(side="left", pady=18)

        right = tk.Frame(hdr, bg=C["bg2"])
        right.pack(side="right", padx=16, pady=10)

        self.lbl_count = tk.Label(right, text="", bg=C["bg2"], fg=C["dim"], font=F_SMALL)
        self.lbl_count.pack(side="right", padx=(12, 0))

        self.btn_refresh = tk.Label(
            right, text="↻  Refresh",
            bg=C["bg4"], fg=C["text"], font=F_UI,
            padx=14, pady=6, cursor="hand2",
        )
        self.btn_refresh.bind("<Button-1>", lambda e: self._refresh_registry())
        self.btn_refresh.bind("<Enter>",    lambda e: self.btn_refresh.config(bg=C["accent"], fg="#fff"))
        self.btn_refresh.bind("<Leave>",    lambda e: self.btn_refresh.config(bg=C["bg4"], fg=C["text"]))
        self.btn_refresh.pack(side="right")

        self.btn_hook = tk.Label(
            right, text="⚡ Install Hook",
            bg=C["accent"], fg="#fff", font=F_UI,
            padx=14, pady=6, cursor="hand2",
        )
        self.btn_hook.bind("<Button-1>", lambda e: self._hook_btn_click())
        self.btn_hook.bind("<Enter>",    lambda e: self.btn_hook.config(bg=C["bg3"]))
        self.btn_hook.bind("<Leave>",    lambda e: self._refresh_hook_btn())
        self.btn_hook.pack(side="right", padx=(0, 8))

        tk.Frame(self, bg=C["border"], height=1).pack(fill="x")

    # ── Body ──────────────────────────────────────────────────────────────────
    def _build_body(self):
        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True)
        self._build_left(body)
        tk.Frame(body, bg=C["border"], width=1).pack(side="left", fill="y")
        self._build_right(body)

    # ── Left: search + filter + list ──────────────────────────────────────────
    def _build_left(self, parent):
        left = tk.Frame(parent, bg=C["bg"], width=380)
        left.pack(side="left", fill="both")
        left.pack_propagate(False)

        # Search bar
        sf = tk.Frame(left, bg=C["bg2"])
        sf.pack(fill="x")
        si = tk.Frame(sf, bg=C["bg3"])
        si.pack(fill="x", padx=12, pady=10)
        tk.Label(si, text="🔍", bg=C["bg3"], fg=C["dim"], font=F_EMOJI).pack(side="left", padx=(8, 0))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._filter())
        tk.Entry(si, textvariable=self.search_var,
                 bg=C["bg3"], fg=C["text"], insertbackground=C["text"],
                 relief="flat", font=F_UI, bd=0,
                 ).pack(side="left", fill="x", expand=True, ipady=7, padx=6)

        # Filter tabs
        ff = tk.Frame(left, bg=C["bg2"])
        ff.pack(fill="x")
        self.filter_var  = tk.StringVar(value="all")
        self._ftabs: dict = {}
        for val, lbl in [("all", "All"), ("installed", "Installed"), ("new", "Not Installed")]:
            t = tk.Label(ff, text=lbl, bg=C["bg2"], fg=C["dim"],
                         font=F_SMALL, pady=7, padx=16, cursor="hand2")
            t.pack(side="left")
            t.bind("<Button-1>", lambda e, v=val: self._set_filter(v))
            self._ftabs[val] = t
        self._set_filter("all")
        tk.Frame(left, bg=C["border"], height=1).pack(fill="x")

        # Pack list — name Listbox + count Listbox + shared scrollbar
        lf = tk.Frame(left, bg=C["bg"])
        lf.pack(fill="both", expand=True)

        sb = tk.Scrollbar(lf, orient="vertical")
        sb.pack(side="right", fill="y", padx=(0, 1))

        self.listbox_cnt = tk.Listbox(
            lf,
            bg=C["bg"], fg=C["dim"],
            selectbackground=C["sel"], selectforeground=C["yellow"],
            activestyle="none", relief="flat", bd=0,
            font=F_UI,
            highlightthickness=0,
            width=7,
            takefocus=False,
        )
        self.listbox_cnt.pack(side="right", fill="y")

        self.listbox_name = tk.Listbox(
            lf,
            bg=C["bg"], fg=C["text"],
            selectbackground=C["sel"], selectforeground=C["text"],
            activestyle="none", relief="flat", bd=0,
            font=F_UI,
            highlightthickness=0,
        )
        self.listbox_name.pack(side="left", fill="both", expand=True)

        # Scroll sync
        def _yscroll(*args):
            sb.set(*args)
            self.listbox_cnt.yview_moveto(args[0])

        def _yview(*args):
            self.listbox_name.yview(*args)
            self.listbox_cnt.yview(*args)

        self.listbox_name.config(yscrollcommand=_yscroll)
        self.listbox_cnt.config(yscrollcommand=lambda *a: None)
        sb.config(command=_yview)

        def _cnt_click(e):
            idx = self.listbox_cnt.nearest(e.y)
            self.listbox_name.selection_clear(0, "end")
            self.listbox_name.selection_set(idx)
            self.listbox_name.activate(idx)
            self._on_listbox_select()
            return "break"

        def _cnt_scroll(e):
            self.listbox_name.yview_scroll(int(-1 * (e.delta / 120)), "units")
            return "break"

        self.listbox_name.bind("<<ListboxSelect>>", lambda e: self._on_listbox_select())
        self.listbox_cnt.bind("<Button-1>",  _cnt_click)
        self.listbox_cnt.bind("<MouseWheel>", _cnt_scroll)

    # ── Right: detail panel ───────────────────────────────────────────────────
    def _build_right(self, parent):
        self.right = tk.Frame(parent, bg=C["bg2"])
        self.right.pack(side="left", fill="both", expand=True)
        self._show_placeholder()

    def _show_placeholder(self):
        for w in self.right.winfo_children():
            w.destroy()
        f = tk.Frame(self.right, bg=C["bg2"])
        f.place(relx=0.5, rely=0.44, anchor="center")
        tk.Label(f, text="🎵", bg=C["bg2"], fg=C["dim2"], font=("Segoe UI Emoji", 52)).pack()
        tk.Label(f, text="Select a Voice Pack",
                 bg=C["bg2"], fg=C["dim"], font=("Segoe UI", 13)).pack(pady=10)
        tk.Label(f, text="Click a pack from the list on the left to see details.",
                 bg=C["bg2"], fg=C["dim2"], font=F_SMALL).pack()

    # ── Build detail panel ────────────────────────────────────────────────────
    def _build_detail(self, pack: dict):
        for w in self.right.winfo_children():
            w.destroy()

        name    = pack["name"]
        display = pack.get("display_name", name)
        is_inst = name in self.installed_packs
        is_act  = name == self.active_pack
        manifest = read_manifest(name) if is_inst else None

        # ── Fixed top area ──
        top = tk.Frame(self.right, bg=C["bg2"])
        top.pack(fill="x", padx=24, pady=(20, 0))

        # Pack name + badge
        nr = tk.Frame(top, bg=C["bg2"])
        nr.pack(fill="x")
        tk.Label(nr, text=display, bg=C["bg2"], fg=C["text"],
                 font=("Segoe UI", 18), anchor="w", wraplength=500
                 ).pack(side="left")

        if is_act:
            tk.Label(nr, text=" ▶ Active ", bg=C["green"], fg="#001a10",
                     font=F_SMALL, padx=2, pady=2).pack(side="left", padx=(10, 0), anchor="center")
        elif is_inst:
            tk.Label(nr, text=" ✓ Installed ", bg=C["bg4"], fg=C["cyan"],
                     font=F_SMALL, padx=2, pady=2).pack(side="left", padx=(10, 0), anchor="center")
        else:
            tk.Label(nr, text=" Not Installed ", bg=C["dim2"], fg=C["dim"],
                     font=F_SMALL, padx=2, pady=2).pack(side="left", padx=(10, 0), anchor="center")

        # Meta
        repo = pack.get("source_repo", "")
        ref  = pack.get("source_ref", "")
        tk.Label(top, text=f"{repo}  @  {ref}",
                 bg=C["bg2"], fg=C["dim"], font=F_MONO, anchor="w",
                 ).pack(fill="x", pady=(6, 14))

        tk.Frame(self.right, bg=C["border"], height=1).pack(fill="x", padx=24)

        # ── Scrollable content ──
        mid = tk.Frame(self.right, bg=C["bg2"])
        mid.pack(fill="both", expand=True)
        _, content = scrollable(mid, C["bg2"])

        if manifest:
            self._render_manifest(content, manifest, name)
        else:
            self._render_basic(content, pack)

        # ── Progress bar (always packed, height controlled by inner widgets) ──
        self.prog_frame = tk.Frame(self.right, bg=C["bg2"])
        self.prog_frame.pack(fill="x")
        self.prog_var   = tk.DoubleVar(value=0)
        self._prog_bar = ttk.Progressbar(self.prog_frame, variable=self.prog_var,
                        style="Prog.Horizontal.TProgressbar", maximum=100)
        self.lbl_prog = tk.Label(self.prog_frame, text="",
                                  bg=C["bg2"], fg=C["dim"], font=F_SMALL)
        self._prog_visible = False

        self._btn_sep = tk.Frame(self.right, bg=C["border"], height=1)
        self._btn_sep.pack(fill="x")

        # ── Button row ──
        bf = tk.Frame(self.right, bg=C["bg2"])
        bf.pack(fill="x", padx=24, pady=14)

        self.btn_install   = action_btn(bf, "⬇  Install",  C["accent"], "#fff", self._do_install,   hover=C["bg4"])
        self.btn_activate  = action_btn(bf, "▶  Activate", C["bg4"],    C["text"], self._do_activate, hover=C["green"])
        self.btn_preview   = action_btn(bf, "♪  Preview",  C["bg4"],    C["text"], self._do_preview,  hover=C["cyan"])
        self.btn_uninstall = action_btn(bf, "✕  Remove",   C["bg4"],    C["red"],  self._do_uninstall, hover=C["red"])

        self.btn_install.pack(side="left",  padx=(0, 6))
        self.btn_activate.pack(side="left", padx=(0, 6))
        self.btn_preview.pack(side="left",  padx=(0, 6))
        self.btn_uninstall.pack(side="right")

        self._refresh_buttons()

    # ── Manifest rendering ────────────────────────────────────────────────────
    def _render_manifest(self, parent: tk.Frame, m: dict, pack_name: str):
        info = tk.Frame(parent, bg=C["bg2"])
        info.pack(fill="x", padx=24, pady=(14, 10))

        author = m.get("author", {})
        aname  = author.get("name", "-") if isinstance(author, dict) else str(author)
        for lbl, val in [("Author",   aname),
                         ("Language", m.get("language", "-")),
                         ("Version",  m.get("version", "-"))]:
            col = tk.Frame(info, bg=C["bg2"])
            col.pack(side="left", padx=(0, 28))
            tk.Label(col, text=lbl, bg=C["bg2"], fg=C["dim"],  font=F_SMALL).pack(anchor="w")
            tk.Label(col, text=val, bg=C["bg2"], fg=C["text"], font=F_UI).pack(anchor="w")

        tk.Frame(parent, bg=C["border"], height=1).pack(fill="x", padx=24, pady=(0, 10))

        cats  = m.get("categories", {})
        total = 0

        for cat_key, cat_data in cats.items():
            sounds = cat_data.get("sounds", [])
            total += len(sounds)
            icon, label, color = CAT_META.get(cat_key, ("•", cat_key, C["dim"]))

            card = tk.Frame(parent, bg=C["card"], pady=0)
            card.pack(fill="x", padx=24, pady=(0, 8))

            ch = tk.Frame(card, bg=C["card2"])
            ch.pack(fill="x")
            tk.Label(ch, text=f"  {icon}  {label}", bg=C["card2"], fg=color,
                     font=F_HEAD, pady=8).pack(side="left")
            tk.Label(ch, text=f"{len(sounds)} snd  ", bg=C["card2"], fg=C["dim"],
                     font=F_SMALL).pack(side="right")

            for s in sounds:
                lbl_text  = s.get("label", Path(s["file"]).stem)
                file_path = PACKS_DIR / pack_name / s["file"]

                row = tk.Frame(card, bg=C["card"])
                row.pack(fill="x", padx=8, pady=1)

                pb = tk.Label(row, text=" ▶ ", bg=C["bg4"], fg=C["accent"],
                              font=F_SMALL, padx=4, pady=3, cursor="hand2")
                pb.pack(side="left", padx=(4, 8), pady=3)

                tk.Label(row, text=f'"{lbl_text}"', bg=C["card"], fg=C["text"],
                         font=F_UI, anchor="w").pack(side="left", fill="x", expand=True)

                tk.Label(row, text=Path(s["file"]).name, bg=C["card"], fg=C["dim"],
                         font=F_MONO, anchor="e").pack(side="right", padx=8)

                def _bind_play(btn, fp=file_path, rl=lbl_text):
                    btn.bind("<Button-1>", lambda e: self._play_single(str(fp), rl))
                    btn.bind("<Enter>",    lambda e: btn.config(bg=C["accent"], fg="#fff"))
                    btn.bind("<Leave>",    lambda e: btn.config(bg=C["bg4"], fg=C["accent"]))
                _bind_play(pb)

        tk.Frame(parent, bg=C["border"], height=1).pack(fill="x", padx=24, pady=(6, 0))
        tk.Label(parent, text=f"  Total {total} sounds",
                 bg=C["bg2"], fg=C["yellow"], font=F_UI,
                 ).pack(anchor="w", padx=24, pady=8)

    def _render_basic(self, parent: tk.Frame, pack: dict):
        f = tk.Frame(parent, bg=C["bg2"])
        f.pack(fill="x", padx=24, pady=20)
        tk.Label(f, text="Source Repository", bg=C["bg2"], fg=C["dim"], font=F_SMALL).pack(anchor="w")
        tk.Label(f, text=pack.get("source_repo", ""),
                 bg=C["bg2"], fg=C["text"], font=F_MONO).pack(anchor="w", pady=(2, 16))
        tk.Label(f, text="Install to see the list of sounds by category with individual play buttons.",
                 bg=C["bg2"], fg=C["dim"], font=F_SMALL).pack(anchor="w")

    # ── Hook button state ─────────────────────────────────────────────────────
    def _refresh_hook_btn(self):
        if not hasattr(self, "btn_hook"):
            return
        if self.hook_installed:
            self.btn_hook.config(text="✓ Hook Active", bg=C["bg4"], fg=C["green"])
        else:
            self.btn_hook.config(text="⚡ Install Hook", bg=C["accent"], fg="#fff")

    def _hook_btn_click(self):
        if self.hook_installed:
            self._do_uninstall_hooks()
        else:
            self._do_install_hooks()

    def _do_install_hooks(self):
        ok, msg = install_hooks()
        if ok:
            self._sync_local()
            self._set_status(msg)
        else:
            messagebox.showerror("Error", msg)

    def _do_uninstall_hooks(self):
        if not messagebox.askyesno(
            "Remove Hook",
            "Remove the Claude Code hook?\nSounds will stop playing.",
        ):
            return
        ok, msg = uninstall_hooks()
        if ok:
            self._sync_local()
            self._set_status(msg)
        else:
            messagebox.showerror("Error", msg)

    # ── Status bar ────────────────────────────────────────────────────────────
    def _build_statusbar(self):
        tk.Frame(self, bg=C["border"], height=1).pack(fill="x")
        bar = tk.Frame(self, bg=C["bg2"], height=26)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)

        self.lbl_status = tk.Label(bar, text="Ready", bg=C["bg2"], fg=C["dim"],
                                   font=F_SMALL, anchor="w")
        self.lbl_status.pack(side="left", padx=14, pady=4)

        self.lbl_active = tk.Label(bar, text="", bg=C["bg2"], fg=C["green"],
                                   font=F_SMALL, anchor="e")
        self.lbl_active.pack(side="right", padx=14, pady=4)

    # ══════════════════════════════════════════════════════════════════════════
    #  Filter
    # ══════════════════════════════════════════════════════════════════════════
    def _set_filter(self, val: str):
        self.filter_var.set(val)
        for k, t in self._ftabs.items():
            t.config(fg=C["accent"] if k == val else C["dim"],
                     bg=C["bg3"]   if k == val else C["bg2"])
        self._filter()

    # ══════════════════════════════════════════════════════════════════════════
    #  Data loading
    # ══════════════════════════════════════════════════════════════════════════
    def _initial_load(self):
        self._sync_local()
        # First run (hooks not installed) → auto-install
        if not self.hook_installed:
            ok, _ = install_hooks()
            if ok:
                self._sync_local()  # refresh button state
        self._set_status("Loading registry...")
        threading.Thread(target=self._fetch_reg, args=(False,), daemon=True).start()

    def _sync_local(self):
        self.installed_packs = get_installed_packs()
        self.active_pack     = get_active_pack()
        self.hook_installed  = check_hook_installed()
        self.sound_counts = {}
        for pn in self.installed_packs:
            m = read_manifest(pn)
            if m:
                self.sound_counts[pn] = count_sounds(m)
        act = f"▶  Active: {self.active_pack}" if self.active_pack else "No active pack"
        self.lbl_active.config(text=act)
        self._refresh_hook_btn()

    def _fetch_reg(self, force: bool):
        try:
            self.all_packs = load_registry(force)
            self.after(0, self._on_loaded)
        except Exception as e:
            self.after(0, lambda: self._set_status(f"Error: {e}", error=True))
            self.after(0, lambda: self.btn_refresh.config(state="normal"))

    def _on_loaded(self):
        self._sync_local()
        self._filter()
        inst  = len(self.installed_packs)
        total = len(self.all_packs)
        self.lbl_count.config(text=f"{total} packs  |  {inst} installed")
        self._set_status(f"{total} packs loaded  ({inst} installed)")

    def _refresh_registry(self):
        self._set_status("Refreshing registry...")
        threading.Thread(target=self._fetch_reg, args=(True,), daemon=True).start()

    # ══════════════════════════════════════════════════════════════════════════
    #  Pack list rendering
    # ══════════════════════════════════════════════════════════════════════════
    def _filter(self):
        q     = self.search_var.get().lower().strip()
        ftype = self.filter_var.get()
        res   = []
        for p in self.all_packs:
            if q and q not in p["name"].lower() and q not in p.get("display_name","").lower():
                continue
            inst = p["name"] in self.installed_packs
            if ftype == "installed" and not inst:
                continue
            if ftype == "new" and inst:
                continue
            res.append(p)

        active  = [p for p in res if p["name"] == self.active_pack]
        inst    = [p for p in res if p["name"] in self.installed_packs and p["name"] != self.active_pack]
        others  = [p for p in res if p["name"] not in self.installed_packs]
        self.filtered_packs = active + inst + others
        self._populate_list()

    def _populate_list(self):
        if not hasattr(self, "listbox_name"):
            return

        prev = self.selected_pack.get("name") if self.selected_pack else None
        self.listbox_name.delete(0, "end")
        self.listbox_cnt.delete(0, "end")
        restore_idx = None

        for i, pack in enumerate(self.filtered_packs):
            name    = pack["name"]
            display = pack.get("display_name", name)
            is_inst = name in self.installed_packs
            is_act  = name == self.active_pack
            cnt     = self.sound_counts.get(name)

            if is_act:
                prefix, fg = "▶ ", C["green"]
            elif is_inst:
                prefix, fg = "✓ ", C["text"]
            else:
                prefix, fg = "  ", C["dim"]

            self.listbox_name.insert("end", f"{prefix}{display}")
            self.listbox_name.itemconfig(i, fg=fg)

            cnt_str = f"{cnt} snd" if cnt is not None else ""
            self.listbox_cnt.insert("end", cnt_str)
            self.listbox_cnt.itemconfig(i, fg=C["dim"])

            if name == prev:
                restore_idx = i

        if restore_idx is not None:
            self.listbox_name.selection_set(restore_idx)
            self.listbox_cnt.selection_set(restore_idx)
            self.listbox_name.see(restore_idx)

    def _on_listbox_select(self, _event=None):
        sel = self.listbox_name.curselection()
        if not sel:
            return
        idx   = sel[0]
        packs = self.filtered_packs
        if idx >= len(packs):
            return
        self.listbox_cnt.selection_clear(0, "end")
        self.listbox_cnt.selection_set(idx)
        self.selected_pack = packs[idx]
        self._build_detail(self.selected_pack)

    # ══════════════════════════════════════════════════════════════════════════
    #  Button state
    # ══════════════════════════════════════════════════════════════════════════
    def _refresh_buttons(self):
        if not hasattr(self, "btn_install"):
            return
        if not self.selected_pack:
            for b in [self.btn_install, self.btn_activate, self.btn_preview, self.btn_uninstall]:
                b.disable()
            return

        name    = self.selected_pack["name"]
        is_inst = name in self.installed_packs
        is_act  = name == self.active_pack

        if is_inst or self._busy:
            self.btn_install.disable()
        else:
            self.btn_install.enable()

        if not is_inst or is_act or self._busy:
            self.btn_activate.disable()
        else:
            self.btn_activate.enable()

        if is_inst:
            self.btn_preview.enable()
        else:
            self.btn_preview.disable()

        if not is_inst or self._busy:
            self.btn_uninstall.disable()
        else:
            self.btn_uninstall.enable()

    # ══════════════════════════════════════════════════════════════════════════
    #  Actions
    # ══════════════════════════════════════════════════════════════════════════
    def _show_progress(self, visible: bool):
        """Show/hide progress bar (pack position fixed, toggle inner widgets)."""
        if visible and not self._prog_visible:
            self._prog_bar.pack(fill="x", padx=24, pady=(8, 2))
            self.lbl_prog.pack(anchor="w", padx=24, pady=(0, 6))
            self._prog_visible = True
        elif not visible and self._prog_visible:
            self._prog_bar.pack_forget()
            self.lbl_prog.pack_forget()
            self._prog_visible = False

    def _do_install(self):
        if not self.selected_pack or self._busy:
            return
        pack = self.selected_pack
        self._busy = True
        self._refresh_buttons()
        self.btn_install.config(text="Installing...")
        self._show_progress(True)
        self.prog_var.set(0)

        def _prog(done, total):
            pct = done / total * 100 if total else 0
            self.after(0, lambda: self.prog_var.set(pct))

        def _stat(msg):
            self.after(0, lambda: [self._set_status(msg), self.lbl_prog.config(text=msg)])

        def _run():
            ok, msg = install_pack(pack, progress_cb=_prog, status_cb=_stat)
            self.after(0, lambda: self._after_install(ok, msg, pack))

        threading.Thread(target=_run, daemon=True).start()

    def _after_install(self, ok: bool, msg: str, pack: dict):
        self._show_progress(False)
        self.btn_install.config(text="⬇  Install")
        self._busy = False
        if ok:
            self._set_status(msg)
            self._sync_local()
            self._filter()
            self.selected_pack = pack
            self._build_detail(pack)
        else:
            self._set_status("Installation failed", error=True)
            messagebox.showerror("Installation Failed", msg)
        self._refresh_buttons()

    def _do_activate(self):
        if not self.selected_pack:
            return
        name = self.selected_pack["name"]
        if name not in self.installed_packs:
            messagebox.showinfo("Notice", "Please install the pack first.")
            return
        try:
            set_active_pack(name)
            self._sync_local()
            self._filter()
            self._build_detail(self.selected_pack)
            self._set_status(f"'{self.selected_pack.get('display_name', name)}' activated")
        except Exception as e:
            messagebox.showerror("Error", f"Activation failed: {e}")
        self._refresh_buttons()

    def _do_preview(self):
        if not self.selected_pack:
            return
        name = self.selected_pack["name"]
        if name not in self.installed_packs:
            return
        if play_random(name):
            self._set_status(f"'{self.selected_pack.get('display_name', name)}' random play...")

    def _play_single(self, file_path: str, label: str):
        if not Path(file_path).exists():
            self._set_status(f"File not found: {Path(file_path).name}", error=True)
            return
        play_sound(file_path)
        self._set_status(f"Playing: {label}")

    def _do_uninstall(self):
        if not self.selected_pack or self._busy:
            return
        name    = self.selected_pack["name"]
        display = self.selected_pack.get("display_name", name)
        if self.active_pack == name:
            messagebox.showwarning("Cannot Remove",
                f"'{display}' is currently the active pack.\nPlease activate another pack before removing this one.")
            return
        if not messagebox.askyesno("Confirm Remove", f"Remove '{display}' pack?"):
            return
        ok, msg = uninstall_pack(name)
        if ok:
            self.selected_pack = None
            self._sync_local()
            self._filter()
            self._show_placeholder()
            self._set_status(msg)
        else:
            messagebox.showerror("Error", msg)

    # ── Global mousewheel handler ─────────────────────────────────────────────
    def _on_global_scroll(self, event):
        """Walk up from the event widget to find the nearest scrollable Canvas."""
        if not hasattr(event, "delta") or event.delta == 0:
            return
        widget = event.widget
        if isinstance(widget, tk.Listbox):
            return
        step = int(-1 * (event.delta / 120))
        while widget and widget is not self:
            if isinstance(widget, tk.Canvas):
                widget.yview_scroll(step, "units")
                return
            widget = getattr(widget, "master", None)

    # ── Status display ────────────────────────────────────────────────────────
    def _set_status(self, msg: str, error: bool = False):
        self.lbl_status.config(text=msg, fg=C["red"] if error else C["dim"])


# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    App().mainloop()
