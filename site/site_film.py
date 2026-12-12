#!/usr/bin/env python3
"""site_film.py: the site filling with bays, played back from a record of the site model (task 334).

    python3 site/site_film.py RECORD [--gif OUT.gif] [--close OUT.gif] [--mp4 OUT.mp4]
                              [--stills OUT.png] [--json OUT.json] [--raw DIR]
                              [--palette NAME] [--hold S]

Draws every frame from the record alone (site_model.py's JSON lines): the rows, each bay when
the record sets it, every rover where the record puts it (orange: carrying a bay), the cell and
its moves, the clock of the record's working days (site_clock.py) with night where its day lines
put it, and counters of what the record has set by then. The figures in the picture (modules,
MWdc, day and hour, the run's modules a day and days) are the record's own; the speed-up is the
film's. Nothing is typed in: what a frame says comes from the record or the film's own timing.

  --gif    the whole build from above, 720 px wide, for the README
  --mp4    the same at 1920x1080, --seconds long (default 36), H.264; made on request only: the
           README's film script no longer writes it, and the README shows one resolution (the
           landing page's film is drawn with it and kept at 720 lines: landing_films.sh site)
  --close  a closer view of the same record: a few rows next to the cell over --close-hours of
           working time, chosen by the record (the window in which the cell stands still and the
           bays set lie closest to it)
  --stills four frames (start, a quarter, half, the end) drawn at 1920x1080, in one PNG
  --json   what the films show and their last frames' counters (pages.py writes the README's
           section from it)
  --palette the colours by name (PALETTES): "blueprint" is the landing page's, light
  --hold   seconds the last frame is held before the film loops (default: the MP4 2, the GIF 2.5)

Python 3 standard library and ffmpeg (fonts: DejaVu Sans Mono). Raw frames go to --raw (default
$HOME/video), never to a memory-backed /tmp.
"""

import argparse
import bisect
import gzip
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import site_clock  # noqa: E402

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
CHARS = "".join(chr(c) for c in range(32, 127)) + "×·–"
PANEL = (17, 21, 27)
INK = (232, 234, 238)
DIM = (150, 156, 164)
AMBER = (255, 190, 60)
GROUND = (165, 156, 118)
GRAVEL = (196, 188, 164)
PILES = (118, 110, 86)
MODULE = (30, 58, 112)
FRESH = (130, 205, 255)
CELL = (225, 45, 35)
LADEN = (255, 150, 25)
EMPTY = (250, 250, 250)
DARK = (10, 10, 10)
NIGHT = (0.70, 0.62, 0.42)  # how much each of R, G, B falls at full night
TRACK = (55, 62, 72)  # the bar the share of bays set fills
# The other palettes, by name (--palette): each replaces colours above. "blueprint" is the
# landing page's (tools/landing/style.css): its paper and sheet, navy ink, the blue of its bays
# and the amber of its sun; night is a dusk on paper, not a dark field.
PALETTES = {
    "blueprint": {
        "PANEL": (251, 253, 255),
        "INK": (12, 42, 77),
        "DIM": (77, 106, 140),
        "AMBER": (176, 100, 0),
        "GROUND": (241, 246, 251),
        "GRAVEL": (222, 233, 245),
        "PILES": (168, 194, 226),
        "MODULE": (29, 95, 174),
        "FRESH": (86, 160, 240),
        "CELL": (214, 108, 0),
        "LADEN": (240, 150, 20),
        "EMPTY": (255, 255, 255),
        "DARK": (12, 42, 77),
        "NIGHT": (0.20, 0.15, 0.07),
        "TRACK": (216, 229, 242),
    },
}


def fmt_int(n):
    return "{:,}".format(int(round(n)))


# ------------------------------------------------------------------ the record


class Record:
    """A site record (site/README.md, "The record") as the film reads it."""

    def __init__(self, lines):
        self.rows, self.bays, self.cells, self.cell_waits, self.days = [], [], [], [], []
        trips = {}
        self.header = self.summary = None
        for s in lines:
            if not s.strip():
                continue
            r = json.loads(s)
            kind = r.get("type")
            if kind == "header":
                self.header = r
            elif kind == "row":
                self.rows.append(r)
            elif kind == "bay":
                self.bays.append(r)
            elif kind == "rover":
                trips.setdefault(r["rover"], []).append(r)
            elif kind == "cell":
                self.cells.append(r)
            elif kind == "wait" and r["who"] == "cell":
                self.cell_waits.append(r)
            elif kind == "day":
                self.days.append(r)
            elif kind == "summary":
                self.summary = r
        if self.header is None or self.summary is None:
            raise ValueError("not a whole site record: no header or no summary")
        if not self.days or "commit" not in self.header or "site" not in self.header:
            raise ValueError(
                "a record of site-record 1 before task 334: no day lines, commit or site; remake it"
            )
        self.bays.sort(key=lambda b: (b["set"], b["row"], b["k"]))
        self.set_times = [b["set"] for b in self.bays]
        self.cum_modules = []
        n = 0
        for b in self.bays:
            n += b["modules"]
            self.cum_modules.append(n)
        self.tracks = [Track(trips[r]) for r in sorted(trips)]
        self.cells.sort(key=lambda c: c["t"])
        self.cell_waits.sort(key=lambda w: w["t0"])
        self.wait_t0 = [w["t0"] for w in self.cell_waits]
        p = self.header["params"]
        self.hours, self.starts = p["hours_a_day"], p["work_starts_h"]
        self.window = max(
            self.hours, p.get("window_h", self.hours)
        )  # the working window (task 375)
        self.module_w = self.header["site"]["module_w"]
        self.t_first = 0.0
        self.t_last = self.set_times[-1]
        self.c_last = site_clock.clock_of(self.t_last, self.hours, self.starts)

    def placed(self, t):
        """(bays, modules) set by working time t."""
        # 1 us of slack: working time t comes back from the clock (site_clock's round trip), which can
        # land an ulp short of a bay's set time (the last frame at 9.11 h days, task 375)
        i = bisect.bisect_right(self.set_times, t + 1e-6)
        return i, (self.cum_modules[i - 1] if i else 0)

    def cell_at(self, t):
        """(x, y, moving, path) of the cell at working time t."""
        i = max(0, bisect.bisect_right([c["t"] for c in self.cells], t) - 1)
        c = self.cells[i]
        if c["state"] == "moving" and t < c["until"]:
            path = c["path"]
            f = (t - c["t"]) / max(1e-9, c["until"] - c["t"])
            x, y = along(path, f)
            return x, y, True, path
        if c["state"] == "moving":
            return c["path"][-1][0], c["path"][-1][1], False, None
        return c["x"], c["y"], False, None

    def cell_state(self, t):
        i = bisect.bisect_right(self.wait_t0, t) - 1
        for w in self.cell_waits[max(0, i - 3) : i + 1]:
            if w["t0"] <= t < w["t1"]:
                return w["cause"]
        return "building"

    def sun(self, c):
        """0 at day, 1 at night, between in the hour around sunrise and sunset (clock seconds c)."""
        d = min(int(c // 86400.0), len(self.days) - 1)
        line = self.days[d]
        h = self.starts + (c - int(c // 86400.0) * 86400.0) / 3600.0
        if h >= 24.0:  # after midnight: the next date's morning
            line = self.days[min(d + 1, len(self.days) - 1)]
            h -= 24.0
        rise, down = line["sunrise_h"], line["sunset_h"]
        day = min(max((h - rise + 0.5), 0.0), 1.0) * min(max((down + 0.5 - h), 0.0), 1.0)
        return 1.0 - day

    def case(self):
        """The case in words: the reference, or what differs from it and what limits it."""
        c = self.header["case"]
        second = self.header["site"].get("case")  # task 380: a second site names its case itself
        if not c:
            return second or "the reference case"
        s = self.summary
        outside = sum(s["waits"][k] for k in ("fleet", "moves", "deliveries")) / s["working_s"]
        names = {"fleet": "fleet %d", "speed": "%.1f m/s", "uptime": "uptime %.2f"}
        return (
            (second + ", " if second else "")
            + ", ".join(names.get(k, k + " %s") % c[k] for k in sorted(c))
            + (": the cell limits" if outside < 0.02 else "")
        )


def along(path, f):
    lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path, path[1:])]
    goal = f * sum(lens)
    for (a, b), L in zip(zip(path, path[1:]), lens):
        if goal <= L and L > 0:
            g = goal / L
            return a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g
        goal -= L
    return path[-1][0], path[-1][1]


class Track:
    """A rover's trips, asked at times that only go forward."""

    def __init__(self, trips):
        self.trips = sorted(trips, key=lambda r: r["points"][0][0])
        self.starts = [r["points"][0][0] for r in self.trips]
        self.i = 0

    def at(self, t):
        """(x, y, laden, heading east-west, modules of the bay carried) at working time t."""
        trips = self.trips
        if t < self.starts[self.i]:  # a film that starts earlier than the last one ended
            self.i = max(0, bisect.bisect_right(self.starts, t) - 1)
        while self.i + 1 < len(trips) and trips[self.i + 1]["points"][0][0] <= t:
            self.i += 1
        pts = trips[self.i]["points"]
        if t <= pts[0][0]:
            return pts[0][1], pts[0][2], False, heading(pts, 1), 0
        if t >= pts[-1][0]:
            return pts[-1][1], pts[-1][2], False, heading(pts, len(pts) - 1), 0
        j = bisect.bisect_right([p[0] for p in pts], t)
        (ta, xa, ya), (tb, xb, yb) = pts[j - 1], pts[j]
        f = 0.0 if tb <= ta else (t - ta) / (tb - ta)
        tr = trips[self.i]
        return (
            xa + (xb - xa) * f,
            ya + (yb - ya) * f,
            tr["laden"],
            heading(pts, j),
            tr.get("modules", 0),
        )


def heading(pts, j):
    j = max(1, min(j, len(pts) - 1))
    while j > 1 and pts[j][1:] == pts[j - 1][1:]:
        j -= 1
    return abs(pts[j][1] - pts[j - 1][1]) >= abs(pts[j][2] - pts[j - 1][2])


# ------------------------------------------------------------------ what a frame says


def labels(rec, c, video_s_per_clock_s):
    """The text of the frame at clock seconds c: every figure from the record."""
    t = site_clock.working_of(c, rec.hours)
    bays, modules = rec.placed(t)
    day, hhmm = site_clock.label(c, rec.starts)
    s = rec.summary
    h_in_day = (c - int(c // 86400.0) * 86400.0) / 3600.0
    stopped = h_in_day >= rec.hours
    state = {
        "building": "building bays",
        "fault": "stopped by a fault",
        "move": "moving to its next pad",
        "fleet": "waiting for a rover",
        "deliveries": "waiting for parts",
    }
    if not stopped:
        cell = state.get(rec.cell_state(t), rec.cell_state(t))
    elif (
        h_in_day < rec.window
    ):  # task 375: the weather's and the public holidays' stop, averaged, ends the window
        cell = "stopped %s-%s: %s" % (
            site_clock.label(rec.hours * 3600.0, rec.starts)[1],
            site_clock.label(rec.window * 3600.0, rec.starts)[1],
            rec.header["site"].get("stop", "weather, mud days, holidays (averaged)"),
        )
    else:
        cell = "site closed %s-%s (working window)" % (
            site_clock.label(rec.window * 3600.0, rec.starts)[1],
            site_clock.label(0.0, rec.starts)[1],
        )
    if rec.cell_at(t)[2] and not stopped:
        cell = "moving to its next pad"
    speedup = 1.0 / video_s_per_clock_s
    return {
        "day": "Day %d  %s  %s" % (day, hhmm, "night" if rec.sun(c) >= 0.5 else "day"),
        "modules": fmt_int(modules),
        "modules_of": "modules set of %s" % fmt_int(s["site_modules"]),
        "mw": "%.1f of %.1f MWdc" % (modules * rec.module_w / 1e6, s["site_mw"]),
        "bays": "%s bays of %s" % (fmt_int(bays), fmt_int(s["bays"])),
        "cell": "the cell: " + cell,
        "speed": "speed ×%s: 1 s = %s"
        % (
            fmt_int(speedup),
            ("%.1f days" % (speedup / 86400.0))
            if speedup >= 86400
            else ("%.0f min" % (speedup / 60.0)),
        ),
        "share": modules / float(s["site_modules"]),
    }


def last_counters(rec, video_s_per_clock_s):
    """The counters of the film's last frame and the record's totals they must equal."""
    lab = labels(rec, rec.c_last, video_s_per_clock_s)
    s = rec.summary
    day, hhmm = site_clock.label(
        site_clock.clock_of(s["working_s"], rec.hours, rec.starts), rec.starts
    )
    return (
        {
            "modules": lab["modules"],
            "mw": lab["mw"],
            "bays": lab["bays"],
            "day": lab["day"].split("  ")[0],
        },
        {
            "modules": fmt_int(s["modules"]),
            "mw": "%.1f of %.1f MWdc" % (s["site_mw"], s["site_mw"]),
            "bays": "%s bays of %s" % (fmt_int(s["bays"]), fmt_int(s["bays"])),
            "day": "Day %d" % day,
        },
    )


# ------------------------------------------------------------------ drawing


class Fonts:
    """Glyphs of DejaVu Sans Mono rasterised once by ffmpeg's drawtext, kept as grey levels."""

    def __init__(self, workdir):
        self.workdir = workdir
        self.atlas = {}
        self.cache = {}

    def glyphs(self, size, bold=False):
        key = (size, bold)
        if key not in self.atlas:
            font = os.path.join(
                FONT_DIR, "DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf"
            )
            adv = int(math.ceil(size * 0.6021))
            h = int(math.ceil(size * 1.25))
            d = os.path.join(self.workdir, "glyphs_%d_%d" % key)
            os.makedirs(d, exist_ok=True)
            chain = []
            for i, ch in enumerate(CHARS):
                p = os.path.join(d, "%d.txt" % i)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(ch)
                chain.append(
                    "drawtext=fontfile=%s:textfile=%s:expansion=none:fontsize=%d:fontcolor=white:"
                    "x=%d:y=0:y_align=font" % (font, p, size, i * adv)
                )
            script = os.path.join(d, "graph.txt")
            with open(script, "w", encoding="utf-8") as f:
                f.write(",".join(chain))
            W = adv * len(CHARS)
            out = subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=black:s=%dx%d:d=1" % (W, h),
                    "-filter_script:v",
                    script,
                    "-frames:v",
                    "1",
                    "-pix_fmt",
                    "gray",
                    "-f",
                    "rawvideo",
                    "-",
                ],
                capture_output=True,
                check=True,
            ).stdout
            self.atlas[key] = (adv, h, W, out)
        return self.atlas[key]

    def rows(self, ch, size, bold, fg, bg):
        """[(dy, R, G, B)] of a character on a plain background (blended once, then cached)."""
        key = (ch, size, bold, fg, bg)
        if key not in self.cache:
            adv, h, W, a = self.glyphs(size, bold)
            i = CHARS.index(ch) if ch in CHARS else CHARS.index("?")
            out = []
            for y in range(h):
                line = a[y * W + i * adv : y * W + (i + 1) * adv]
                if not any(line):
                    continue
                out.append(
                    (y,)
                    + tuple(
                        bytes(int(bg[c] + (fg[c] - bg[c]) * v / 255.0 + 0.5) for v in line)
                        for c in range(3)
                    )
                )
            self.cache[key] = (adv, out)
        return self.cache[key]


class Canvas:
    def __init__(self, W, H, fonts, bg=None):
        bg = (
            PANEL if bg is None else bg
        )  # read when called: --palette sets it after this is defined
        self.W, self.H, self.fonts = W, H, fonts
        self.p = [bytearray(bytes([bg[c]]) * (W * H)) for c in range(3)]

    def copy(self):
        c = Canvas.__new__(Canvas)
        c.W, c.H, c.fonts = self.W, self.H, self.fonts
        c.p = [bytearray(x) for x in self.p]
        return c

    def rect(self, x0, y0, x1, y1, rgb):
        x0, x1 = max(0, int(x0)), min(self.W, int(x1))
        y0, y1 = max(0, int(y0)), min(self.H, int(y1))
        if x1 <= x0 or y1 <= y0:
            return
        n = x1 - x0
        for c in range(3):
            run = bytes([rgb[c]]) * n
            p = self.p[c]
            for y in range(y0, y1):
                o = y * self.W + x0
                p[o : o + n] = run

    def text(self, x, y, s, size, fg=None, bg=None, bold=False):
        """Draws s with its top at y; returns the x after it."""
        fg, bg = INK if fg is None else fg, PANEL if bg is None else bg
        x = int(x)
        for ch in s:
            adv, rows = self.fonts.rows(ch, size, bold, fg, bg)
            if x + adv > self.W:
                break
            for dy, r, g, b in rows:
                yy = int(y) + dy
                if 0 <= yy < self.H:
                    o = yy * self.W + x
                    self.p[0][o : o + adv] = r
                    self.p[1][o : o + adv] = g
                    self.p[2][o : o + adv] = b
            x += adv
        return x

    def tint(self, x0, y0, x1, y1, k):
        if k <= 0.0:
            return
        tables = [bytes(int(v * (1.0 - NIGHT[c] * k) + 0.5) for v in range(256)) for c in range(3)]
        for c in range(3):
            p = self.p[c]
            for y in range(y0, y1):
                o = y * self.W
                p[o + x0 : o + x1] = p[o + x0 : o + x1].translate(tables[c])

    def gbrp(self):
        return bytes(self.p[1]) + bytes(self.p[2]) + bytes(self.p[0])


class View:
    """World (x east, y north, m) to the map's pixels."""

    def __init__(self, box, px0, py0, side):
        (wx0, wy0, wx1, wy1) = box
        self.s = side / max(wx1 - wx0, wy1 - wy0)
        self.ox = px0 + (side - (wx1 - wx0) * self.s) / 2.0 - wx0 * self.s
        self.oy = py0 + (side - (wy1 - wy0) * self.s) / 2.0 + wy1 * self.s
        self.px0, self.py0, self.side = px0, py0, side

    def x(self, x):
        return self.ox + x * self.s

    def y(self, y):
        return self.oy - y * self.s

    def box(self, x0, y0, x1, y1, min_px=1):
        a, b = self.x(x0), self.x(x1)
        c, d = self.y(y1), self.y(y0)
        ia, ic = int(math.floor(a + 0.5)), int(math.floor(c + 0.5))
        ib, id_ = (
            max(ia + min_px, int(math.floor(b + 0.5))),
            max(ic + min_px, int(math.floor(d + 0.5))),
        )
        return ia, ic, ib, id_


class Film:
    """One view of a record: the base (ground, tracks, rows) and the frames drawn over it."""

    def __init__(self, rec, W, H, fonts, box, close=False, night_levels=None):
        self.rec, self.W, self.H, self.close = rec, W, H, close
        # Rows closer than 3 pixels apart are drawn as solid strips their pitch wide: thinner
        # stripes alias into bands (moire), worst after a GIF's palette.
        self.solid = (
            not close
            and rec.header["geometry"]["pitch_m"]
            * (H - 24.0 * H / 1080.0)
            / max(box[2] - box[0], box[3] - box[1])
            < 3.0
        )
        self.night_levels = night_levels
        self.u = H / 1080.0
        m = int(round(12 * self.u))
        side = H - 2 * m
        self.map = (m, m, m + side, m + side)
        self.view = View(box, m, m, side)
        self.px = m + side + int(round(28 * self.u))
        self.base = Canvas(W, H, fonts)
        self.base.rect(m, m, m + side, m + side, GROUND)
        self.draw_tracks()
        self.n_drawn = 0
        self.fresh = []

    # the map
    def clip(self, x0, y0, x1, y1, rgb, canvas=None):
        mx0, my0, mx1, my1 = self.map
        (canvas or self.base).rect(max(x0, mx0), max(y0, my0), min(x1, mx1), min(y1, my1), rgb)

    def draw_tracks(self):
        g, v = self.rec.header["geometry"], self.view
        widths = g.get("corridor_widths_m") or [g["corridor_width_m"]] * len(
            g["corridors_y"]
        )  # task 482
        for cy, w in zip(g["corridors_y"], widths):
            if w <= 0:  # no corridor (the reference's outer two since task 482)
                continue
            half = w / 2.0
            self.clip(*v.box(-50.0, cy - half, g["width_m"] + 50.0, cy + half), GRAVEL)
        for rx in g["roads_x"]:
            half = g["road_width_m"] / 2.0
            self.clip(*v.box(rx - half, -50.0, rx + half, g["height_m"] + 50.0), GRAVEL)
        for r in self.rec.rows:
            if self.close:  # each bay's place: its piles, a line along the row
                self.clip(*v.box(r["x"] - 0.15, r["y0"], r["x"] + 0.15, r["y1"]), PILES)
            elif not self.solid:  # a line of piles is narrower than a pixel: half its colour
                self.columns(r["x"] - 0.5 / v.s, r["x"] + 0.5 / v.s, r["y0"], r["y1"], PILES, 0.5)

    def bay_px(self, b, rgb, canvas=None):
        g, v = self.rec.header["geometry"], self.view
        L = g["bay_length_m"][str(b["modules"])]
        hw = g["module_m"][0] / 2.0
        if self.solid:
            p = g["pitch_m"] / 2.0
            self.clip(
                *v.box(b["x"] - p, b["y"] - L / 2.0, b["x"] + p, b["y"] + L / 2.0), rgb, canvas
            )
            return
        if not self.close:
            self.columns(
                b["x"] - hw, b["x"] + hw, b["y"] - L / 2.0, b["y"] + L / 2.0, rgb, 1.0, canvas
            )
            return
        self.modules(b["x"], b["y"], L, b["modules"], False, rgb, canvas)

    def columns(self, x0, x1, y0, y1, rgb, weight, canvas=None):
        """A north-south strip narrower than a few pixels, over the ground, each column of pixels
        in the share of it the strip covers (no moire from rounding)."""
        v = self.view
        a, b = v.x(x0), v.x(x1)
        ya, yb = int(math.floor(v.y(y1) + 0.5)), int(math.floor(v.y(y0) + 0.5))
        for col in range(int(math.floor(a)), int(math.ceil(b))):
            cov = weight * (min(b, col + 1.0) - max(a, float(col)))
            if cov <= 0.0:
                continue
            mix = tuple(
                int(GROUND[c] + (rgb[c] - GROUND[c]) * min(1.0, cov) + 0.5) for c in range(3)
            )
            self.clip(col, ya, col + 1, max(yb, ya + 1), mix, canvas)

    def modules(self, x, y, L, n, east_west, rgb, canvas=None):
        """A bay's modules one by one (close view), along y (or x when east_west)."""
        hw = self.rec.header["geometry"]["module_m"][0] / 2.0
        pitch = L / n
        for i in range(n):
            a = -L / 2.0 + i * pitch + 0.05
            b = a + pitch - 0.1
            if east_west:
                self.clip(*self.view.box(x + a, y - hw, x + b, y + hw), rgb, canvas)
            else:
                self.clip(*self.view.box(x - hw, y + a, x + hw, y + b), rgb, canvas)

    def advance(self, t):
        """Sets into the base every bay the record has set by t; the ones new since the last
        frame are returned (drawn bright on this frame only)."""
        bays = self.rec.bays
        new = []
        while self.n_drawn < len(bays) and bays[self.n_drawn]["set"] <= t:
            b = bays[self.n_drawn]
            self.bay_px(b, MODULE)
            new.append(b)
            self.n_drawn += 1
        return new

    def frame(self, c, video_s_per_clock_s, fresh_clock_s):
        """The frame at clock seconds c; bays set in the fresh_clock_s before it are bright."""
        rec, v, u = self.rec, self.view, self.u
        t = site_clock.working_of(c, rec.hours)
        since = site_clock.working_of(max(0.0, c - fresh_clock_s), rec.hours)
        self.fresh = [b for b in self.fresh + self.advance(t) if b["set"] > since]
        f = self.base.copy()
        for b in self.fresh:
            self.bay_px(b, FRESH, f)
        k = rec.sun(c)
        if self.night_levels:
            k = round(k * (self.night_levels - 1)) / float(self.night_levels - 1)
        mx0, my0, mx1, my1 = self.map
        f.tint(mx0, my0, mx1, my1, k)
        # the rovers (lit: they work at night) and the cell, over them from afar, under them close by
        if self.close:
            self.cell(f, t)
        out = 0
        for tr in rec.tracks:
            x, y, laden, ew, n = tr.at(t)
            out += laden
            if self.close:
                self.rover_close(f, x, y, laden, ew, n)
            else:
                r = max(2, int(round(3.5 * u)))
                px, py = int(v.x(x)), int(v.y(y))
                self.clip(px - r - 1, py - r - 1, px + r + 1, py + r + 1, DARK, f)
                self.clip(px - r, py - r, px + r, py + r, LADEN if laden else EMPTY, f)
        if not self.close:
            self.cell(f, t)
        if not self.close and rec.header["site"].get("label"):
            self.site_label(f)
        lab = labels(rec, c, video_s_per_clock_s)
        lab["out"] = "%d of %d rovers out with a bay" % (out, len(rec.tracks))
        self.panel(f, lab)
        return f, lab

    def cell(self, f, t):
        v, u = self.view, self.u
        cx, cy, moving, path = self.rec.cell_at(t)
        pad = self.rec.header["geometry"]["cell_pad_m"]
        if moving:
            for a, b in zip(path, path[1:]):
                self.clip(
                    *v.box(
                        min(a[0], b[0]),
                        min(a[1], b[1]),
                        max(a[0], b[0]),
                        max(a[1], b[1]),
                        max(1, int(2 * u)),
                    ),
                    CELL,
                    f,
                )
        x0, y0, x1, y1 = v.box(
            cx - pad[0] / 2.0, cy - pad[1] / 2.0, cx + pad[0] / 2.0, cy + pad[1] / 2.0
        )
        grow_x = max(0, max(10, int(18 * u)) - (x1 - x0)) // 2 + max(1, int(2 * u))
        grow_y = max(0, max(6, int(10 * u)) - (y1 - y0)) // 2 + max(1, int(2 * u))
        self.clip(x0 - grow_x, y0 - grow_y, x1 + grow_x, y1 + grow_y, EMPTY, f)
        o = max(1, int(2 * u))
        self.clip(x0 - grow_x + o, y0 - grow_y + o, x1 + grow_x - o, y1 + grow_y - o, CELL, f)

    def rover_close(self, f, x, y, laden, ew, n):
        rv, g = self.rec.header["rover"], self.rec.header["geometry"]
        hl, hw = rv["length"] / 2.0, rv["width"] / 2.0
        if ew:
            box = (x - hl, y - hw, x + hl, y + hw)
        else:
            box = (x - hw, y - hl, x + hw, y + hl)
        x0, y0, x1, y1 = self.view.box(*box)
        self.clip(x0 - 1, y0 - 1, x1 + 1, y1 + 1, DARK, f)
        self.clip(x0, y0, x1, y1, LADEN if laden else EMPTY, f)
        if laden:  # the bay it carries, along its way, over it
            L = g["bay_length_m"][str(n)]
            self.modules(x, y, L, n, ew, MODULE, f)
            ex0, ey0, ex1, ey1 = self.view.box(
                *(
                    (x - L / 2, y - 1.3, x + L / 2, y + 1.3)
                    if ew
                    else (x - 1.3, y - L / 2, x + 1.3, y + L / 2)
                )
            )
            for a in (
                (ex0 - 1, ey0 - 1, ex1 + 1, ey0),
                (ex0 - 1, ey1, ex1 + 1, ey1 + 1),
                (ex0 - 1, ey0, ex0, ey1),
                (ex1, ey0, ex1 + 1, ey1),
            ):
                self.clip(*a, LADEN, f)

    def site_label(self, f):
        """Task 380: a second site's label, from the record's header (the site file's own words), in a dark box
        on the map: beside the site when there is room, else across the map's foot."""
        rec, v, u = self.rec, self.view, self.u
        mx0, my0, mx1, my1 = self.map
        pad = int(round(16 * u))
        x0 = int(v.x(rec.header["geometry"]["width_m"] + 40.0))
        if mx1 - pad - x0 < (mx1 - mx0) * 0.4:
            x0 = mx0 + pad
        x1 = mx1 - pad
        size = max(11, int(round(26 * u)))
        adv = int(math.ceil(size * 0.6021))
        line = int(size * 1.35)
        n = max(10, (x1 - x0 - 2 * pad) // adv)
        words, rows, cur = rec.header["site"]["label"].split(), [], ""
        for w in words:
            if cur and len(cur) + 1 + len(w) > n:
                rows.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        rows.append(cur)
        head = "A SECOND CASE AT ANOTHER SITE"[:n]
        h = 2 * pad + line * (len(rows) + 1) + int(8 * u)
        y0 = my0 + pad if x0 > mx0 + pad else my1 - pad - h
        f.rect(x0, y0, x1, y0 + h, PANEL)
        y = y0 + pad
        f.text(x0 + pad, y, head, size, AMBER, bold=True)
        y += line + int(8 * u)
        for r in rows:
            f.text(x0 + pad, y, r, size, INK)
            y += line

    # the panel
    def panel(self, f, lab):
        rec, u = self.rec, self.u
        x = self.px
        s1, s2, s3 = max(13, int(round(30 * u))), max(11, int(round(25 * u))), int(round(62 * u))
        line = int(s2 * 1.32)
        y = int(round(18 * u))
        h, s = rec.header, rec.summary
        f.text(x, y, "SIMULATION", s1, AMBER, bold=True)
        y += int(s1 * 1.3)
        f.text(x, y, "the site model's run, played back", s2, DIM)
        y += line
        f.text(x, y, "at commit %s, cell %s" % (h["commit"], h["version"]), s2, DIM)
        y += line
        f.text(x, y, "%s, %.1f MWdc" % (h["site"]["name"].split(",")[0], s["site_mw"]), s2)
        y += line
        f.text(
            x,
            y,
            "%d rovers at %.1f m/s, %g h a day" % (s["fleet"], s["speed"], s["hours_a_day"]),
            s2,
            DIM,
        )
        y += line
        f.text(x, y, rec.case(), s2, DIM)
        y += line
        f.text(x, y, "the cell builds bays, rovers set them", s2, DIM)
        y += line + int(14 * u)
        f.text(x, y, lab["day"], s1, INK, bold=True)
        y += int(s1 * 1.5)
        f.text(x, y, lab["modules"], s3, INK, bold=True)
        y += int(s3 * 1.2)
        f.text(x, y, lab["modules_of"], s2, DIM)
        y += line
        f.text(x, y, lab["mw"], s1, INK, bold=True)
        y += int(s1 * 1.3)
        f.text(x, y, lab["bays"], s2, DIM)
        y += line
        bw, bh = self.W - x - int(28 * u), max(3, int(10 * u))
        f.rect(x, y, x + bw, y + bh, TRACK)
        f.rect(x, y, x + int(round(bw * lab["share"])), y + bh, FRESH)
        y += bh + int(14 * u)
        f.text(x, y, lab["cell"], s2)
        y += line
        f.text(x, y, lab["out"], s2)
        y += line + int(14 * u)
        f.text(x, y, "this run: %s modules a day," % fmt_int(s["modules_per_day"]), s2, AMBER)
        y += line
        f.text(x, y, "the site in %.1f days" % s["days"], s2, AMBER)
        if s.get(
            "ramp_days_lost"
        ):  # task 408: the first weeks' days are in the build's, not on the clock
            y += line
            f.text(
                x, y, "%.1f of them the first weeks' slower start" % s["ramp_days_lost"], s2, DIM
            )
        y += line + int(14 * u)
        f.text(x, y, lab["speed"], s2, DIM)
        y += line
        sw = int(s2 * 0.8)
        for rgb, what in (
            (MODULE, "modules set"),
            (FRESH, "set this frame" if not self.close else "just set"),
            (CELL, "the cell (its pad)"),
            (LADEN, "rover with a bay"),
            (EMPTY, "rover, empty"),
        ):
            top = y + int(s2 * 0.15)
            if max(abs(rgb[c] - PANEL[c]) for c in range(3)) < 24:  # a swatch the panel would hide
                f.rect(x - 1, top - 1, x + sw + 1, top + sw + 1, DARK)
            f.rect(x, top, x + sw, top + sw, rgb)
            f.text(x + sw + int(10 * u), y, what, s2, DIM)
            y += line
        if not self.close:
            f.text(x, y, "markers enlarged; rows to scale", s2, DIM)
        else:
            f.text(
                x, y, "to scale; %d m across" % int(round(self.view.side / self.view.s)), s2, DIM
            )


# ------------------------------------------------------------------ making the films


def overview_box(rec):
    g = rec.header["geometry"]
    if rec.header["site"].get("label") and g["height_m"] > 1.5 * g["width_m"]:
        # task 380: a long, narrow second site stands at the map's left; its label goes beside it
        return (-12.0, -12.0, g["height_m"] + 4.0, g["height_m"] + 4.0)
    return (-12.0, -12.0, g["width_m"] + 4.0, g["height_m"] + 4.0)


def close_window(rec, hours):
    """(t0, t1, box): the window of working time, within one working day and with the cell
    standing still, in which the cell and the bays set lie closest together; its box."""
    H = rec.hours * 3600.0
    span = hours * 3600.0
    best = None
    step = 1800.0
    t = 0.0
    sets = rec.set_times
    while t + span <= rec.t_last:
        if int(t // H) == int((t + span) // H):
            cx, cy, moving, _ = rec.cell_at(t)
            cx2, cy2, moving2, _ = rec.cell_at(t + span)
            if not moving and not moving2 and (cx, cy) == (cx2, cy2):
                i, j = bisect.bisect_left(sets, t), bisect.bisect_right(sets, t + span)
                if j - i >= 4:
                    xs = [cx] + [b["x"] for b in rec.bays[i:j]]
                    ys = [cy] + [b["y"] for b in rec.bays[i:j]]
                    size = max(max(xs) - min(xs), max(ys) - min(ys))
                    key = (size, t)
                    if best is None or key < best[0]:
                        best = (key, t, (min(xs), min(ys), max(xs), max(ys)))
        t += step
    if best is None:
        raise ValueError("no window of %.1f h in one working day with the cell standing" % hours)
    _, t0, (x0, y0, x1, y1) = best
    side = max(x1 - x0, y1 - y0) + 30.0
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    return t0, t0 + span, (mx - side / 2, my - side / 2, mx + side / 2, my + side / 2)


def clocks(c0, c1, n):
    return [c0 + (c1 - c0) * i / float(n - 1) for i in range(n)]


def render(film, cs, hold, video_s_per_clock_s, sink, fresh_s):
    """Draws the frames at clock times cs (then the last one hold times more) into sink; a bay
    stays bright for fresh_s seconds of the film after it is set."""
    lab = None
    f = None
    for c in cs:
        f, lab = film.frame(c, video_s_per_clock_s, fresh_s / video_s_per_clock_s)
        sink(f.gbrp())
    for _ in range(hold):
        sink(f.gbrp())
    return lab


def mp4_timing(rec, seconds, fps, hold_s=2.0):
    """(clock times, hold frames, film seconds a clock second): the whole build, then hold_s held."""
    n = int(round(seconds * fps))
    hold = int(round(hold_s * fps))
    cs = clocks(0.0, rec.c_last, n - hold)
    return cs, hold, (len(cs) / float(fps)) / rec.c_last


def encode_mp4(film, path, seconds, fps, max_bytes, hold_s=2.0):
    cs, hold, vs = mp4_timing(film.rec, seconds, fps, hold_s)
    kbps = int(max_bytes * 8 * 0.9 / seconds / 1000)
    p = subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "gbrp",
            "-s",
            "%dx%d" % (film.W, film.H),
            "-r",
            str(fps),
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "22",
            "-maxrate",
            "%dk" % kbps,
            "-bufsize",
            "%dk" % (2 * kbps),
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            path,
        ],
        stdin=subprocess.PIPE,
    )
    lab = render(film, cs, hold, vs, p.stdin.write, 1.0 / fps)
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg failed on %s" % path)
    return lab, vs


def encode_gif(film, path, cs, fps, hold, vs, raw_dir, colors, fresh_s):
    raw = os.path.join(raw_dir, "site_film_%d.raw" % os.getpid())
    try:
        with open(raw, "wb") as out:
            lab = render(film, cs, hold, vs, out.write, fresh_s)
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "gbrp",
                "-s",
                "%dx%d" % (film.W, film.H),
                "-r",
                str(fps),
                "-i",
                raw,
                "-vf",
                "split[a][b];[a]palettegen=max_colors=%d:stats_mode=full[p];"
                "[b][p]paletteuse=dither=none:diff_mode=rectangle" % colors,
                "-loop",
                "0",
                path,
            ],
            check=True,
        )
    finally:
        if os.path.exists(raw):
            os.remove(raw)
    return lab


def stills(rec, fonts, path, raw_dir, vs, fps):
    """Four frames of the 1080p film (start, a quarter, half, the end), 2 x 2 at 960 x 540."""
    film = Film(rec, 1920, 1080, fonts, overview_box(rec))
    raw = os.path.join(raw_dir, "site_stills_%d.raw" % os.getpid())
    with open(raw, "wb") as out:
        for share in (0.0, 0.25, 0.5, 1.0):
            # the clock at which this share of the modules is set (the start: the first frame)
            if share == 0.0:
                c = 0.0
            else:
                i = min(
                    len(rec.cum_modules) - 1,
                    bisect.bisect_left(rec.cum_modules, share * rec.cum_modules[-1]),
                )
                c = site_clock.clock_of(rec.set_times[i], rec.hours, rec.starts)
            f, _ = film.frame(c, vs, 1.0 / fps / vs)
            out.write(f.gbrp())
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "gbrp",
            "-s",
            "1920x1080",
            "-i",
            raw,
            "-vf",
            "scale=960:540:flags=area,tile=2x2",
            "-frames:v",
            "1",
            path,
        ],
        check=True,
    )
    os.remove(raw)


def probe(path):
    out = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=width,height,nb_frames",
            "-of",
            "json",
            path,
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    j = json.loads(out)
    st = j["streams"][0]
    return {
        "width": st["width"],
        "height": st["height"],
        "seconds": round(float(j["format"]["duration"]), 2),
        "bytes": os.path.getsize(path),
    }


def crew_json(s):
    """The crew by trade and its output per person for the record's summary (task 347; site_crew.py),
    from site/reference_site.json at this checkout (site_film.sh runs on a clean commit)."""
    import site_crew
    import site_inputs

    inp = {"site": site_inputs.site(os.path.dirname(HERE))}
    if "crew" not in inp["site"]:
        return None
    cases = {k: site_crew.crew(inp, s, k) for k in site_crew.CASES}
    ref = cases["reference"]
    return {
        "trades": [
            {"trade": t, "id": i, "part": part, "scales_with": sw, "people": n}
            for t, i, part, sw, n, _ in ref["rows"]
        ],
        "cases": {
            k: {
                "shift": c["shift"],
                "per_day": {p: round(v, 1) for p, v in c["per_day"].items()},
                "mph": {p: round(v, 1) for p, v in c["mph"].items()},
            }
            for k, c in cases.items()
        },
        "bar": inp["site"]["crew"]["bar"],
    }


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("record")
    ap.add_argument("--mp4")
    ap.add_argument("--gif")
    ap.add_argument("--close")
    ap.add_argument("--stills")
    ap.add_argument("--json")
    ap.add_argument("--seconds", type=float, default=36.0)
    ap.add_argument(
        "--command", default="tools/video/site_film.sh", help="the command named in --json"
    )
    ap.add_argument(
        "--best", help="--json of another case, whose figure the README gives below this one"
    )
    ap.add_argument("--gif-seconds", type=float, default=24.0)
    ap.add_argument("--gif-fps", type=int, default=10)
    ap.add_argument("--close-hours", type=float, default=2.0)
    ap.add_argument("--close-seconds", type=float, default=80.0)
    ap.add_argument("--raw", default=os.path.join(os.path.expanduser("~"), "video"))
    ap.add_argument(
        "--palette", choices=sorted(PALETTES), help="the colours by name (default: the dark film's)"
    )
    ap.add_argument(
        "--hold",
        type=float,
        help="seconds the last frame is held (default: the MP4 2, the GIF 2.5)",
    )
    a = ap.parse_args(argv)
    if a.palette:
        globals().update(PALETTES[a.palette])
    os.makedirs(a.raw, exist_ok=True)
    opener = gzip.open if a.record.endswith(".gz") else open
    with opener(a.record, "rt", encoding="utf-8") as f:
        rec = Record(f)
    fonts = Fonts(a.raw)
    shown = {}
    if a.mp4:
        film = Film(rec, 1920, 1080, fonts, overview_box(rec))
        lab, vs = encode_mp4(
            film, a.mp4, a.seconds, 30, 12_000_000, 2.0 if a.hold is None else a.hold
        )
        shown["mp4"] = dict(probe(a.mp4), speedup=round(1.0 / vs), path=a.mp4)
        print("site_film: %s %s" % (a.mp4, shown["mp4"]))
    if a.gif:
        film = Film(rec, 720, 432, fonts, overview_box(rec), night_levels=3)
        hold = int((2.5 if a.hold is None else a.hold) * a.gif_fps)
        n = int(a.gif_seconds * a.gif_fps) - hold
        cs = clocks(0.0, rec.c_last, n)
        vs = (n / float(a.gif_fps)) / rec.c_last
        lab = encode_gif(film, a.gif, cs, a.gif_fps, hold, vs, a.raw, 64, 1.0 / a.gif_fps)
        shown["gif"] = dict(probe(a.gif), speedup=round(1.0 / vs), path=a.gif)
        shown["last_frame"] = {k: lab[k] for k in ("day", "modules", "mw", "bays")}
        print("site_film: %s %s" % (a.gif, shown["gif"]))
    if a.close:
        t0, t1, box = close_window(rec, a.close_hours)
        film = Film(rec, 720, 432, fonts, box, close=True)
        film.advance(t0)
        fps = 12
        hold = int(1.5 * fps)
        n = int(a.close_seconds * fps) - hold
        c0, c1 = (site_clock.clock_of(t, rec.hours, rec.starts) for t in (t0, t1))
        vs = (n / float(fps)) / (c1 - c0)
        encode_gif(film, a.close, clocks(c0, c1, n), fps, hold, vs, a.raw, 48, fresh_s=2.0)
        day, hhmm = site_clock.label(c0, rec.starts)
        shown["close"] = dict(
            probe(a.close),
            speedup=round(1.0 / vs),
            day=day,
            starts=hhmm,
            path=a.close,
            hours=a.close_hours,
            across_m=round(box[2] - box[0]),
        )
        print("site_film: %s %s" % (a.close, shown["close"]))
    if a.stills:
        stills(rec, fonts, a.stills, a.raw, mp4_timing(rec, a.seconds, 30)[2], 30)
        print("site_film: %s" % a.stills)
    if a.json:
        got, want = last_counters(rec, 1.0)
        if got != want:
            print(
                "site_film: the last frame's counters %s are not the record's totals %s"
                % (got, want),
                file=sys.stderr,
            )
            return 1
        s = rec.summary
        out = {
            "commit": rec.header["commit"],
            "case": rec.case(),
            "version": rec.header["version"],
            "site": rec.header["site"]["name"],
            "site_mw": round(s["site_mw"], 1),
            "modules": s["modules"],
            "bays": s["bays"],
            "fleet": s["fleet"],
            "speed": s["speed"],
            "uptime": s["uptime"],
            "hours_a_day": s["hours_a_day"],
            "moves": s["moves"],
            "modules_per_day": round(s["modules_per_day"], 1),
            # task 462: the whole number the film burns and site_run.py prints (1285.46 is 1,285, not the
            # 1,286 of rounding the 1285.5 above again); pages.py shows it
            "modules_per_day_whole": int(round(s["modules_per_day"])),
            "mw_per_day": round(s["mw_per_day"], 3),
            "days": round(s["days"], 1),
            "days_1gw": round(s["days_1gw"], 1),
            "systems_1gw_90d": s["systems_1gw_90d"],
            "cell_alone_per_day": round(s["cell_alone_per_day"], 1),
            "row_end_share": round(s["row_end_share"], 6),
            "last_frame": got,
            "totals": want,
            "films": shown,
            "command": a.command,
            "window": [
                site_clock.label(0.0, rec.starts)[1],
                site_clock.label(rec.window * 3600.0, rec.starts)[1],
            ],
        }
        if (
            "rover_modules" in s
        ):  # records since task 339: the figure counts the rovers' modules only
            out["others_per_day"] = round(s["others_modules"] / s["days"], 1)
            out["crew"] = crew_json(s)
        if a.best:
            with open(a.best, encoding="utf-8") as f:
                b = json.load(f)
            out["best"] = {
                "case": b["case"],
                "modules_per_day": b["modules_per_day"],
                "days": b["days"],
                "modules_per_day_whole": b.get("modules_per_day_whole"),
                "commit": b["commit"],
            }
        with open(a.json, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(out, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
