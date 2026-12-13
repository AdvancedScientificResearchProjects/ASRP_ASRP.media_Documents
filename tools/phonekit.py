#!/usr/bin/env python3
"""Portrait canvas for the phone twins of this hub's figures (used by tools/build_visuals.py and tools/build_hub_visuals.py).

A figure `NAME.<lang>.svg` gets a twin `NAME-mobile.<lang>.svg` drawn for a narrow screen: the same data and the same
visual language (svgkit tokens, dark canvas, measured text), re-flowed into one column. Pages offer the twin through
`<picture><source media="(max-width: 600px)">` (tools/mobile_pictures.py).

Rules kept here, beyond svgkit:
  * canvas width PW = 480 units and no text below PFS_MIN = 15 units, so the smallest text is 12.2 px when a phone shows
    the picture 390 px wide (the hierarchy's SVG instrument asks for 9 px at least);
  * every text box is recorded and checked for overlap and for leaving the canvas; the build aborts on the first one;
  * lines are wrapped to the pixel width with svgkit.wrap, never clipped.
"""
from svgkit import (FS_KICKER, INK, LINE, MUTED, PANEL, RADIUS, TEAL, Canvas, text, text_width, wrap)

PW = 480
PFS_MIN, PFS_BODY, PFS_LEAD, PFS_TITLE = 15, 16, 17, 24
PAD = 24


class Phone(Canvas):
    """A 480-wide svgkit Canvas for a phone twin; `h` may be raised later with `fit_height` before `done`."""

    def __init__(self, h, title, desc, heading, sub, tag, title_size=PFS_TITLE, sub_size=PFS_MIN):
        self.boxes = []
        super().__init__(PW, h, title, desc)
        self.t(PAD, 38, tag, FS_KICKER + 1, TEAL, weight=700, spacing=2)
        y = 38 + title_size + 10
        for ln in wrap(heading, title_size, PW - 2 * PAD, True):
            self.t(PAD, y, ln, title_size, INK, weight=800 if title_size > PFS_TITLE else 700)
            y += title_size + 8
        y += 2
        for ln in wrap(sub, sub_size, PW - 2 * PAD):
            self.t(PAD, y, ln, sub_size, MUTED)
            y += sub_size + 7
        self.top = y + 10  # first free y below the heading block

    def t(self, x, y, s, size=PFS_BODY, fill=INK, anchor="start", weight=400, spacing=0):
        if size < PFS_MIN:
            raise SystemExit("phone twin: text below %d units: %r" % (PFS_MIN, s))
        bold = weight >= 600
        w = text_width(s, size, bold) + spacing * len(s)
        x0 = x if anchor == "start" else (x - w / 2 if anchor == "middle" else x - w)
        if x0 < 8 or x0 + w > self.w - 8 or y - size < 4:
            raise SystemExit("phone twin: text leaves the canvas: %r" % s)
        self.boxes.append((x0, y - size * 0.95, x0 + w, y + size * 0.3, s))
        self.add(text("%.1f" % x, "%.1f" % y, s, size, fill, anchor, weight, spacing))
        return w

    def para(self, x, y, s, size=PFS_MIN, width=PW - 2 * PAD, fill=MUTED, weight=400):
        """Wrapped paragraph starting with its first baseline at y; returns the baseline after the last line."""
        lead = size + 7
        lines = wrap(s, size, width, weight >= 600)
        for i, ln in enumerate(lines):
            self.t(x, y + i * lead, ln, size, fill, "start", weight)
        return y + len(lines) * lead

    def card(self, x, y, w, title, lines, stroke, status=None, title_size=PFS_LEAD, line_size=PFS_MIN, mark=None):
        """A one-column card: bold title, wrapped muted lines, optional status words (text, colour). `mark` is a
        (kind, colour) drawn status shape in the top-right corner; the title wraps clear of it. Returns the bottom y."""
        inner = w - 32 - (26 if mark else 0)
        rows = [(ln, title_size, INK, 700, 0) for ln in wrap(title, title_size, inner, True)]
        for body in lines:  # separate items get a little air between them, wrapped lines of one item do not
            rows += [(ln, line_size, MUTED, 400, 5 if k == 0 and len(rows) > 1 else 0)
                     for k, ln in enumerate(wrap(body, line_size, w - 32))]
        if status:
            rows += [(ln, line_size, status[1], 800, 3 if k == 0 else 0) for k, ln in enumerate(wrap(status[0], line_size, w - 32, True))]
        h = 16 + sum(r[1] + 8 + r[4] for r in rows) + 10
        self.add("<rect x='%s' y='%s' width='%s' height='%s' rx='%d' fill='%s' stroke='%s' stroke-width='1.6'/>"
                 % (x, y, w, h, RADIUS, PANEL, stroke))
        cy = y + 16
        for ln, size, col, weight, gap in rows:
            cy += size + 8 + gap
            self.t(x + 16, cy - 6, ln, size, col, weight=weight)
        if mark:
            self.mark(mark[0], x + w - 22, y + 24, mark[1])
        return y + h

    def rule(self, y, x0=PAD, x1=PW - PAD):
        self.add("<line x1='%s' y1='%.1f' x2='%s' y2='%.1f' stroke='%s' stroke-width='1'/>" % (x0, y, x1, y, LINE))

    def fit_height(self, bottom):
        """Set the canvas height to `bottom` (+ margin) and rewrite the opening tag and background accordingly."""
        h = int(bottom + 18)
        old_open = self.o[0]
        self.o[0] = old_open.replace('viewBox="0 0 %d %d" width="%d" height="%d"' % (self.w, self.h, self.w, self.h),
                                     'viewBox="0 0 %d %d" width="%d" height="%d"' % (self.w, h, self.w, h)).replace(
            "<rect width='%d' height='%d' rx='18'" % (self.w, self.h), "<rect width='%d' height='%d' rx='18'" % (self.w, h))
        if self.o[0] == old_open and h != self.h:
            raise SystemExit("phone twin: could not resize the canvas")
        self.h = h

    def done(self):
        for b in self.boxes:
            if b[3] > self.h - 4:
                raise SystemExit("phone twin: text below the canvas: %r" % b[4])
        for i, a in enumerate(self.boxes):
            for b in self.boxes[i + 1:]:
                if min(a[2], b[2]) - max(a[0], b[0]) > 1 and min(a[3], b[3]) - max(a[1], b[1]) > 1:
                    raise SystemExit("phone twin: text overlap: %r and %r" % (a[4], b[4]))
        return "\n".join(self.o + ["</svg>\n"])


def legend_rows(cv, x, y, items, size=PFS_MIN, width=PW - 2 * PAD, gap=26):
    """Lay out legend items [(draw(cx, cy), label)] left to right, wrapping to a new row when the next one does not fit.
    Returns the baseline below the last row."""
    cx = x
    for draw, label in items:
        w = 20 + text_width(label, size)
        if cx > x and cx + w > x + width:
            cx, y = x, y + size + 12
        draw(cx + 7, y - 5)
        cv.t(cx + 20, y, label, size, INK)
        cx += w + gap
    return y + size + 12
