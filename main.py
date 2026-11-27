# The World Today - 27 November 2026
# One image summarising the world's news of Friday 27 November 2026.
# Pure Python standard library only: own PNG encoder, own 5x7 bitmap font.
# Deterministic: same bytes on every run (fixed layout, fixed palette,
# no timestamps, no randomness, no network).
# Output: /output/entry.png (1024x1024, under 1 MiB).

import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (18, 24, 38)
NAVY = (16, 32, 64)
GOLD = (255, 200, 80)
RED = (178, 34, 34)
GREY = (96, 92, 84)
RULE = (190, 180, 160)
WHITE = (255, 255, 255)

# 5x7 bitmap font, typed from scratch. '#' = ink, '.' = blank.
# Only upper-case letters, digits and common punctuation are needed;
# every string is upper-cased before drawing.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10011", "10101", "11001", "10001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00010", "00100", "00100", "00100"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "01100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "'": ("00100", "00100", "00100", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '/': ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '(': ("00011", "00100", "01000", "01000", "01000", "00100", "00011"),
    ')': ("11000", "00100", "00010", "00010", "00010", "00100", "11000"),
    '&': ("01100", "10010", "10010", "01000", "10101", "10010", "01101"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '=': ("00000", "00000", "01110", "00000", "01110", "00000", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
}


class Canvas:
    def __init__(self):
        self.px = bytearray(PAPER[0] for _ in range(W * H * 3))
        # fill with paper colour
        for i in range(0, W * H * 3, 3):
            self.px[i] = PAPER[0]
            self.px[i + 1] = PAPER[1]
            self.px[i + 2] = PAPER[2]

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            base = (yy * W + x) * 3
            for xx in range(w):
                o = base + xx * 3
                self.px[o] = color[0]
                self.px[o + 1] = color[1]
                self.px[o + 2] = color[2]

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def glyph(self, x, y, ch, scale, color):
        rows = FONT.get(ch)
        if rows is None:
            rows = FONT['?']
        for r in range(7):
            row = rows[r]
            for c in range(5):
                if row[c] == '1':
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, x, y, s, scale, color):
        s = s.upper()
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, color)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s.upper()) * 6 * scale

    def wrap(self, s, scale, maxw):
        """Greedy word wrap; returns list of lines, each fitting maxw."""
        words = s.upper().split(' ')
        lines = []
        cur = ''
        for w in words:
            trial = w if not cur else cur + ' ' + w
            if self.text_width(trial, scale) <= maxw:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines


def png_bytes(canvas):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        c = struct.pack('>I', len(data)) + kind + data
        c += struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    out = b'\x89PNG\r\n\x1a\n'
    out += chunk(b'IHDR', ihdr)
    out += chunk(b'IDAT', comp)
    out += chunk(b'IEND', b'')
    return out


# --- Content: 8 main stories + 30 briefs, all reported 27 Nov 2026 ---

MAINS = [
    ("KUWAIT DRONE STRIKE KILLS TWO",
     "Two Italian workers die in a drone strike blamed on Iran; "
     "Tehran denies it as Gulf tensions spike."),
    ("GAZA STRIKES KILL HAMAS MINISTER",
     "Israel kills Hamas deputy education chief Abu Nada "
     "and his wife; nine dead overnight as the truce frays."),
    ("MACY'S PARADE POSTPONED BY STORM",
     "The 100th Thanksgiving parade moves to Saturday, a first, "
     "as a nor'easter lashes the East Coast."),
    ("UK MIGRATION FALLS TO 1997 LOW",
     "Net migration to Britain drops to its lowest since 1997 "
     "outside the pandemic years, new figures show."),
    ("CHESS TITLE: GUKESH-SINDAROV DRAW",
     "Game 3 of the World Championship ends in a marathon draw; "
     "nothing separates the rivals after three games."),
    ("TRUMP QUESTIONS 'FAKE' GDP DATA",
     "President Trump seeks a probe into US GDP figures after "
     "growth is revised up to 4.3 percent."),
    ("DEPARDIEU TO STAND TRIAL",
     "A French court orders Gerard Depardieu to face trial over "
     "the alleged rape of actress Charlotte Arnould in 2018."),
    ("TANKER CAPSIZES OFF IBIZA",
     "A diesel tanker carrying 7,000 tonnes capsizes near Ibiza; "
     "one crew member is killed and a clean-up ship is sent."),
]

BRIEFS = [
    "NZ FINAL VOTE COUNT DUE TODAY",
    "BLACK FRIDAY: 1 IN 3 SHOPS RAISE SALES",
    "EU LEADERS WEIGH UKRAINE AID",
    "KIM VOWS MORE NUCLEAR WEAPONS",
    "UKRAINE WAR DECISIVE MOMENT IN 2027",
    "NEPAL: 4,000 LANDSLIDE DEAD DECLARED",
    "IRAQ OIL EXPORTS UP TO 3.6M BPD",
    "SUDAN ARMY DOWNS DRONE",
    "CONGO EBOLA CASES PASS 12,000",
    "BELGIUM OPENS MEGA SATELLITE PLANT",
    "EU GIVES LITTLE ON US DRUG PRICES",
    "65 HELD IN MED BORDER SWEEP",
    "US GROUNDS DCA FLIGHTS IN STORM",
    "CAIRO TANKER BLAZE KILLS 31",
    "HOUTHIS HIT SAUDI JAZAN REFINERY",
    "SENATOR DEFECTS TO ONE NATION",
    "AUSTRALIA PARLIAMENT FINAL SITTING",
    "POWERBALL JACKPOT HITS $150M",
    "SYDNEY TREE LIGHTS FAIL, SORRY",
    "POUNDLAND COLLAPSES, 11,000 JOBS RISK",
    "100 LABOUR MPS OPPOSE ROSEBANK",
    "UK NEET YOUTH NEAR 1 MILLION",
    "NHS WARNS OF FLU SPIKE",
    "DURAN DURAN'S ANDY TAYLOR DIES AT 65",
    "FURY MENTAL HEALTH CHECK BEFORE FIGHT",
    "FCC CLEARS SPACEX 1M SATELLITES",
    "MUSK: EVERY US CHILD GETS SHARES",
    "CLAUDE TURNS ARTIFACTS INTO APPS",
    "PANT PLAYS NZ CLUB GAME AS 'STAN STAN'",
    "CALVERT-LEWIN SIGNS LEEDS DEAL TO 2029",
]


def draw():
    c = Canvas()
    # Masthead
    c.rect(0, 0, W, 100, NAVY)
    c.text(32, 20, "THE WORLD TODAY", 6, WHITE)
    c.text(32, 68, "FRIDAY 27 NOVEMBER 2026", 3, GOLD)
    c.text(700, 30, "38 STORIES", 3, WHITE)
    c.text(700, 62, "ONE IMAGE", 2, GOLD)
    c.hline(0, 100, W, RED, 4)

    # Top stories: two columns x four
    y = 118
    c.text(32, y, "TOP STORIES", 3, RED)
    y += 30
    col_x = [32, 528]
    col_w = 464
    top = y
    for col in range(2):
        yy = top
        for i in range(4):
            idx = col * 4 + i
            head, body = MAINS[idx]
            c.text(col_x[col], yy, "%02d" % (idx + 1), 2, RED)
            hl = c.wrap(head, 3, col_w - 40)
            assert len(hl) <= 2, head
            hy = yy
            for line in hl:
                c.text(col_x[col] + 40, hy, line, 3, INK)
                hy += 23
            bl = c.wrap(body, 2, col_w)
            assert len(bl) <= 3, body
            by = hy + 4
            for line in bl:
                c.text(col_x[col], by, line, 2, (48, 48, 48))
                by += 16
            yy = by + 12
            if i < 3:
                c.hline(col_x[col], yy - 6, col_w, RULE, 1)
        # end stories in this column
    # both columns end at same height by construction (4 stories each)
    y = top + 4 * 118
    c.hline(32, y, W - 64, RULE, 2)
    y += 14

    # In brief: two columns x fifteen
    c.text(32, y, "IN BRIEF", 3, RED)
    y += 30
    for col in range(2):
        for i in range(15):
            item = BRIEFS[col * 15 + i]
            assert c.text_width(item, 2) <= col_w, item
            c.text(col_x[col], y + i * 19, item, 2, INK)
    y += 15 * 19 + 10
    c.hline(32, y, W - 64, RULE, 2)
    y += 12
    c.text(32, y, "SOURCES: REUTERS, BBC, NYT, CNN, WSJ - ALL STORIES REPORTED 27 NOV 2026", 2, GREY)
    assert y + 14 <= H - 8, "layout overflow"
    return c


def main():
    outdir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    data = png_bytes(draw())
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    sys.stdout.write("wrote %s (%d bytes)\n" % (path, len(data)))


if __name__ == "__main__":
    main()
