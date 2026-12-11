"""site_geometry.py: the reference site's rows, tracks and the routes rovers drive on them.

Frame: x east, y north, metres, origin at the south-west corner of the array's tracks.
Rows run north-south in bands; between bands run east-west corridors (two one-way lanes,
eastbound south of the centre line, westbound north of it, the cell's pad between them when
it stands there); between columns of blocks run north-south roads (northbound east of the
centre line, southbound west). Between two rows is an aisle, one lane, either way. A rover
drives only on lanes and aisles: never across a row (site/README.md, "Traffic").

Ways (what rovers are kept apart on): ("C", j, "E"|"W") corridor j's lanes, s = x; ("R", k,
"N"|"S") road k's lanes, s = y; ("A", c, b, k) aisle k of block (c, b), s = y; ("K", j) the
pieces across corridor j between a lane and an aisle's mouth or the cell, s = x; ("J", k, j)
the junction of road k and corridor j, where one rover turns at a time (a laden rover
turning sweeps both lanes of the road).
"""

from site_inputs import value

CELL_HALF = 10.0       # the cell's rover lane from its entry to its exit, half (ours, two 20 ft platforms)
CELL_WIDTH = 7.2       # its pad across the corridor (ours)


def role_widths(ws, n):
    """Task 482: n corridors' widths from a site file's list ws (south to north). Its own count: ws as listed. Another
    (a caller that changes the number of bands: a test's small site, the sensitivity's columns of blocks) keeps each
    corridor's role: the outer two as listed, the cell's (the widest, standing at the middle corridor, n - 1) // 2,
    where never_station puts it) and every other one at the list's commonest width between those."""
    if len(ws) == n:
        return list(ws)
    cell = max(ws)
    if n < 3:
        return [cell] * n
    # Task 491: only corridors with lanes (6 m and wider) are candidates: a paired layout's gaps serve no band, and a
    # caller that changes the band count serves each band from its nearer end (Site.corridor_of).
    inner = [w for w in ws[1:-1] if w != cell and w >= 6.0] or [cell]
    out = [max(set(inner), key=lambda w: (inner.count(w), w))] * n
    out[0], out[-1], out[(n - 1) // 2] = ws[0], ws[-1], cell
    return out


class Site:
    def __init__(self, data, bay_length):
        lay = data["layout"]
        self.pitch = value(lay, "row_pitch_m")
        self.rows_per_block = int(value(lay, "rows_per_block"))
        self.cols = int(value(lay, "blocks_east_west"))
        self.bands = int(value(lay, "blocks_north_south"))
        # Each corridor's own width, south to north (task 479's study, the reference's since task 482), or one width
        # for every corridor (corridor_width_m, the second sites'). cw: that one width, None when they differ.
        cws = lay.get("corridor_widths_m")
        self.cws = (role_widths([float(w) for w in value(cws)], self.bands + 1) if cws
                    else [value(lay, "corridor_width_m")] * (self.bands + 1))
        self.cw = self.cws[0] if len(set(self.cws)) == 1 else None
        self.rw = value(lay, "road_width_m")
        self.overlap = value(lay, "joint_overlap_m")
        self.module_length = value(data["module"], "length_m")
        self.module_width = value(data["module"], "width_m")
        self.laydown = tuple(value(lay, "laydown"))
        self.row_bays = [int(m) for m in value(lay, "row_bays")]
        # Task 525: bays south of the row's drive (the row is built out from it both ways); None: the row's centre.
        self.drive_after = int(value(lay, "drive_after_bays")) if "drive_after_bays" in lay else None
        if self.drive_after is not None and not 0 < self.drive_after < len(self.row_bays):
            raise ValueError("drive_after_bays %d: not within a row of %d bays" % (self.drive_after, len(self.row_bays)))
        self.bay_length = bay_length
        # Bay centres along a row from its south end; the row's length.
        self.bay_offsets = []
        y = 0.0
        for m in self.row_bays:
            L = bay_length[m]
            self.bay_offsets.append(y + L / 2)
            y += L - self.overlap
        self.row_length = y + self.overlap
        self.block_width = self.rows_per_block * self.pitch
        self.width = self.cols * self.block_width + (self.cols + 1) * self.rw
        if len(self.cws) != self.bands + 1:
            raise ValueError("corridor_widths_m: %d widths for %d corridors" % (len(self.cws), self.bands + 1))
        self.height = self.bands * self.row_length + sum(self.cws)
        # Lanes 3 m in from each corridor's edges (none in a corridor under 6 m: no route uses one).
        self.lane_offs = [w / 2 - 3.0 if w >= 6.0 else None for w in self.cws]
        self.lane_off = self.lane_offs[0] if self.cw is not None else None
        # Task 491: the corridor that serves each band, south to north, as the site file names it (band_corridors: b
        # from its south end, b + 1 its north end), or None: each band from whichever end is nearer the cell. A caller
        # that changes the number of bands (a test's small site, the sensitivity's columns) gets None, as role_widths
        # keeps the corridors' roles.
        bc = lay.get("band_corridors")
        self.serve = [int(j) for j in value(bc)] if bc and len(value(bc)) == self.bands else None
        for b, j in enumerate(self.serve or []):
            if j not in (b, b + 1) or self.lane_offs[j] is None:
                raise ValueError("band_corridors: band %d from corridor %d (%g m): not one of its ends with lanes"
                                 % (b, j, self.cws[j]))

    # --- coordinates -------------------------------------------------------------
    def road_x(self, k):
        return k * (self.block_width + self.rw) + self.rw / 2

    def block_x0(self, c):
        return self.rw + c * (self.block_width + self.rw)

    def corridor_y(self, j):
        return j * self.row_length + sum(self.cws[:j]) + self.cws[j] / 2

    def band_y0(self, b):
        return b * self.row_length + sum(self.cws[:b + 1])

    def row_x(self, c, i):
        return self.block_x0(c) + self.pitch * (i + 0.5)

    def aisle_x(self, c, k):
        return self.block_x0(c) + self.pitch * k

    def lane_y(self, j, d):
        off = self.lane_offs[j]
        if off is None:
            raise ValueError("corridor %d is %g m wide: no lanes" % (j, self.cws[j]))
        return self.corridor_y(j) + (-off if d == "E" else off)

    def road_lane_x(self, k, d):
        return self.road_x(k) + (self.rw / 4 if d == "N" else -self.rw / 4)

    def rows(self):
        """Every row: (c, b, i)."""
        return [(c, b, i) for b in range(self.bands) for c in range(self.cols)
                for i in range(self.rows_per_block)]

    def modules(self):
        return len(self.rows()) * sum(self.row_bays)

    # --- routes ------------------------------------------------------------------
    def corridor_of(self, b, x_from, j_from):
        """The corridor a row of band b is served from: the site file's (task 491), else the one of its two ends nearer
        by track."""
        if self.serve is not None:
            return self.serve[b]
        return min((b, b + 1), key=lambda j: (self._ew_ns(x_from, j_from, x_from, j), j))

    def _ew_ns(self, x1, j1, x2, j2):
        if j1 == j2:
            return abs(x1 - x2)
        k = self.best_road(x1, x2)
        return abs(x1 - self.road_x(k)) + abs(self.corridor_y(j1) - self.corridor_y(j2)) + abs(self.road_x(k) - x2)

    def best_road(self, x1, x2):
        return min(range(self.cols + 1), key=lambda k: (abs(x1 - self.road_x(k)) + abs(self.road_x(k) - x2), k))

    def corridor_path(self, x1, j1, x2, j2):
        """Points from corridor j1 at x1 to corridor j2 at x2 on the lanes (the first and last on lanes)."""
        if j1 == j2:
            d = "E" if x2 >= x1 else "W"
            y = self.lane_y(j1, d)
            return [(x1, y), (x2, y)]
        k = self.best_road(x1, x2)
        dn = "N" if j2 > j1 else "S"
        xr = self.road_lane_x(k, dn)
        d1 = "E" if xr >= x1 else "W"
        d2 = "E" if x2 >= xr else "W"
        y1, y2 = self.lane_y(j1, d1), self.lane_y(j2, d2)
        return [(x1, y1), (xr, y1), (xr, y2), (x2, y2)]

    def to_bay(self, station, row, j, k):
        """A laden rover's points from the cell's exit to its stop in the in-aisle beside bay k."""
        c, b, i = row
        xs, js = station
        x_in = self.row_x(c, i) + self.pitch / 2
        y_bay = self.band_y0(b) + self.bay_offsets[k]
        mouth = self.corridor_y(j) + (self.cws[j] / 2 if j == b else -self.cws[j] / 2)
        pts = [(xs + CELL_HALF, self.corridor_y(js))]
        pts += self.corridor_path(xs + CELL_HALF, js, x_in, j)
        pts += [(x_in, mouth), (x_in, y_bay)]
        return dedupe(pts)

    def from_bay(self, station, row, j, k):
        """An unladen rover's points from the out-aisle beside bay k to the cell's entry."""
        c, b, i = row
        xs, js = station
        x_out = self.row_x(c, i) - self.pitch / 2
        y_bay = self.band_y0(b) + self.bay_offsets[k]
        mouth = self.corridor_y(j) + (self.cws[j] / 2 if j == b else -self.cws[j] / 2)
        pts = [(x_out, y_bay), (x_out, mouth)]
        pts += self.corridor_path(x_out, j, xs - CELL_HALF, js)
        pts += [(xs - CELL_HALF, self.corridor_y(js))]
        return dedupe(pts)

    def station_to_station(self, a, b):
        pts = [(a[0] - CELL_HALF, self.corridor_y(a[1]))]
        pts += self.corridor_path(a[0] - CELL_HALF, a[1], b[0] - CELL_HALF, b[1])
        pts += [(b[0] - CELL_HALF, self.corridor_y(b[1]))]
        return dedupe(pts)

    # --- ways --------------------------------------------------------------------
    def way_of_segment(self, p, q):
        """The way a straight piece of route lies on: a lane, an aisle, or a connector ("K", axis,
        coordinate): a piece across a corridor between a lane and an aisle's mouth or the cell."""
        (x1, y1), (x2, y2) = p, q
        if abs(y1 - y2) < 1e-9:
            for j in range(self.bands + 1):
                if self.lane_offs[j] is None:              # no lanes (task 482)
                    continue
                for d in "EW":
                    if abs(y1 - self.lane_y(j, d)) < 1e-6:
                        return ("C", j, d), x1, x2
            return ("K", "y", round(y1, 3)), x1, x2
        if abs(x1 - x2) < 1e-9:
            for k in range(self.cols + 1):
                for d in "NS":
                    if abs(x1 - self.road_lane_x(k, d)) < 1e-6:
                        return ("R", k, d), y1, y2
            a = self.aisle_at(x1, min(y1, y2), max(y1, y2))
            if a is not None:
                return a, y1, y2
            j = min(range(self.bands + 1), key=lambda j: abs(self.corridor_y(j) - (y1 + y2) / 2))
            return ("K", j), x1, x1   # across corridor j: kept apart from others across it by x
        return None

    def aisle_at(self, x, ylo, yhi):
        for c in range(self.cols):
            k = round((x - self.block_x0(c)) / self.pitch)
            if 0 <= k <= self.rows_per_block and abs(self.aisle_x(c, k) - x) < 1e-6:
                for b in range(self.bands):
                    y0 = self.band_y0(b)
                    if ylo >= y0 - 1e-6 and yhi <= y0 + self.row_length + 1e-6:
                        return ("A", c, b, k)
                return None
        return None

    def junction_at(self, x, y):
        for k in range(self.cols + 1):
            if abs(x - self.road_x(k)) <= self.rw / 2 + 1e-6:
                for j in range(self.bands + 1):
                    if abs(y - self.corridor_y(j)) <= self.cws[j] / 2 + 1e-6:
                        return ("J", k, j)
        return None

    def crossings(self, p, q):
        """The lanes a straight piece of route crosses: [(way, s, fraction along p->q)]."""
        (x1, y1), (x2, y2) = p, q
        out = []
        if abs(x1 - x2) < 1e-9 and abs(y1 - y2) > 1e-9:      # north-south piece: corridor lanes
            lo, hi = min(y1, y2), max(y1, y2)
            for j in range(self.bands + 1):
                if self.lane_offs[j] is None:              # a corridor with no lanes (task 482): nothing to cross
                    continue
                for d in "EW":
                    y = self.lane_y(j, d)
                    if lo + 1e-6 < y < hi - 1e-6:
                        out.append((("C", j, d), x1, (y - y1) / (y2 - y1)))
        elif abs(y1 - y2) < 1e-9 and abs(x1 - x2) > 1e-9:    # east-west piece: road lanes
            lo, hi = min(x1, x2), max(x1, x2)
            for k in range(self.cols + 1):
                for d in "NS":
                    x = self.road_lane_x(k, d)
                    if lo + 1e-6 < x < hi - 1e-6:
                        out.append((("R", k, d), y1, (x - x1) / (x2 - x1)))
        return out

    def describe(self):
        """The geometry as the record writes it (site/README.md, "Record")."""
        return {
            "frame": "x east, y north, m; origin the south-west corner of the tracks",
            "width_m": round(self.width, 3), "height_m": round(self.height, 3),
            "pitch_m": self.pitch, "row_length_m": round(self.row_length, 3),
            "module_m": [self.module_length, self.module_width],
            "row_bays": self.row_bays,
            **({"drive_after_bays": self.drive_after} if self.drive_after is not None else {}),   # task 525
            "bay_offsets_m": [round(o, 3) for o in self.bay_offsets],
            "bay_length_m": {str(m): L for m, L in sorted(self.bay_length.items())},
            "blocks": {"columns": self.cols, "bands": self.bands, "rows_each": self.rows_per_block,
                       "x0": [round(self.block_x0(c), 3) for c in range(self.cols)],
                       "y0": [round(self.band_y0(b), 3) for b in range(self.bands)]},
            "corridors_y": [round(self.corridor_y(j), 3) for j in range(self.bands + 1)],
            # Task 482: one width (the second sites') as before; widths that differ (the reference's) as a list, each
            # corridor's lanes' offset from its centre beside them (null: a corridor with no lanes).
            **({"corridor_width_m": self.cw, "lane_offset_m": self.lane_off} if self.cw is not None
               else {"corridor_widths_m": self.cws, "lane_offsets_m": self.lane_offs}),
            **({"band_corridors": self.serve} if self.serve is not None else {}),   # task 491: each band's corridor
            "roads_x": [round(self.road_x(k), 3) for k in range(self.cols + 1)],
            "road_width_m": self.rw,
            "cell_pad_m": [2 * CELL_HALF, CELL_WIDTH],
            "laydown": list(self.laydown),
        }


def dedupe(pts):
    out = []
    for p in pts:
        if not out or abs(out[-1][0] - p[0]) > 1e-9 or abs(out[-1][1] - p[1]) > 1e-9:
            out.append(p)
    return out


def length(pts):
    return sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(pts, pts[1:]))
