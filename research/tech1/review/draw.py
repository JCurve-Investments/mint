"""Draw 12 random exam detections (seeded) into one PNG with PIL. Dot = first bar, blue = completion (stage 1), red/green = breakout bar."""
import os, json, numpy as np, pandas as pd
from PIL import Image, ImageDraw
R = os.environ["E8_RAW"] + "/tech1"; NM = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/names.json")); P = pd.read_parquet(f"{R}/panel.parquet", columns=["m", "seg", "i", "date", "c", "role", "liquid", "kind"]); Q = pd.read_parquet("/tmp/rev/Q.parquet"); Q = Q[Q["pat"] < 16]; Q = Q[Q.brk == 1]; g = np.random.default_rng(4)
S = pd.concat([Q[Q["pat"] == p].sample(1, random_state=11) for p in (0, 1, 2, 3, 4, 5, 6, 7, 11, 13, 14, 15)]); W, H = 430, 300; I = Image.new("RGB", (4 * W, 3 * H), "white"); d = ImageDraw.Draw(I)
for q, e in enumerate(S.itertuples()):
    x = P[(P.m == e.m) & (P.seg == e.seg)].sort_values("i").c.values; t1, t2, s = int(e.t1), int(e.t2), int(e.t1 - e.length); a, b = max(0, s - 30), min(len(x), t2 + 12); c = x[a:b]; ox, oy = (q % 4) * W, (q // 4) * H; X = lambda i: ox + 10 + (i - a) * (W - 20) / (b - a); Y = lambda v: oy + H - 15 - (v - c.min()) / (c.max() - c.min()) * (H - 50)
    d.line([(X(a + j), Y(v)) for j, v in enumerate(c)], fill="black", width=2)
    for i, col in ((s, "orange"), (t1, "blue"), (t2, "green" if e.dir > 0 else "red")): d.line([(X(i), oy + 25), (X(i), oy + H - 12)], fill=col); d.ellipse([X(i) - 4, Y(x[i]) - 4, X(i) + 4, Y(x[i]) + 4], outline=col, width=2)
    d.text((ox + 8, oy + 4), f"{NM[int(e.pat)]} | {e.m} {str(e.date)[:10]} k{e.k} len {int(e.length)} q {e.quality:.2f}", fill="black"); d.rectangle([ox, oy, ox + W - 1, oy + H - 1], outline="gray")
I.save("/tmp/rev/draw.png")
