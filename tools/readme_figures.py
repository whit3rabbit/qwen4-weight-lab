"""Draw the README figures from the archived evidence. Python 3.10+, standard library only.

GitHub strips CSS from READMEs, so the charts on the Pages site cannot be reused there.
This script draws standalone SVGs in the same palette. Every number is computed from
E02, E09, E10–E24, E27 and E29; the asserts stop the build if a total drifts.

    python tools/readme_figures.py          # write docs/figures/*.svg
    python tools/readme_figures.py --check  # fail if the committed files are stale
"""
from collections import defaultdict
from html import escape
from pathlib import Path
import csv
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / "evidence"
OUT = ROOT / "docs" / "figures"

# Palette shared with docs/index.html
NAVY, PAPER, INK, MUTED, LINE = "#182944", "#faf9f5", "#192638", "#536074", "#d7d9dd"
ACCENT, GREEN, ORANGE = "#3746a8", "#087466", "#b54720"
BASEBAR, CUTBAR, LABEL, NOTE, HEAD = "#afbcef", "#73d8c2", "#bdc9fb", "#ced9ee", "#99ecda"
SERIF = "Georgia,'Times New Roman',serif"
SANS = "system-ui,-apple-system,'Segoe UI',sans-serif"
MONO = "ui-monospace,SFMono-Regular,Consolas,monospace"


def rows(name):
    with (E / name).open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def pct(x):
    return f"{100 * x:.2f}%"


def text(x, y, s, size=16, fill=INK, family=SANS, weight="normal", anchor="start", spacing=None):
    extra = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x:g}" y="{y:g}" font-family="{family}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')


def svg(width, height, title, body):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img">',
        f"<title>{escape(title)}</title>", *body, "</svg>", ""])


# ---------------------------------------------------------------- measured inputs
hold = defaultdict(dict)
for r in rows("04-holdout.csv"):
    hold[r["name"]][(r["suite"], int(r["source_index"]))] = r
assert sorted(hold) == ["adaptive1", "base", "exact", "first_2"]
assert all(len(v) == 48 and v.keys() == hold["base"].keys() for v in hold.values())

pairs = {r["variant"]: r for r in rows("holdout-pairs.csv") if r["suite"] == "all" and r["reference"] == "base"}


def tokens(name, suite=None, field="tokens"):
    return sum(int(r[field]) for (s, _), r in hold[name].items() if suite in (None, s))


def correct(name):
    return sum(r["correct"] == "True" for r in hold[name].values())


assert tokens("base") == 27884 and tokens("first_2") == 22717
assert abs(1 - tokens("first_2") / tokens("base") - float(pairs["first_2"]["all_saved"])) < 1e-12

plans = json.loads((E / "04-plans.json").read_text())
directions = {k: sum(plans[k]["ranks"]) for k in ("adaptive1", "first_2")}
matrices = {k: sum(1 for x in plans[k]["ranks"] if x) for k in ("adaptive1", "first_2")}
changed = len(rows("02-spectra.csv"))
assert (directions, matrices["first_2"], changed) == ({"adaptive1": 119, "first_2": 107}, 71, 130)

variants = set()
for f in ("04-discovery.csv", "04-controls-addendum.csv", "04-strength-addendum.csv",
          "04-directions-addendum.csv", "04-first2-addendum.csv", "04-extended.csv"):
    variants |= {r["name"] for r in rows(f)}
assert len(variants) == 58


# ---------------------------------------------------------------- figure 1: holdout
def holdout():
    w, h, left, barmax = 900, 330, 150, 560
    base_total = tokens("base")
    saved = float(pairs["first_2"]["all_saved"])
    lo, hi = float(pairs["first_2"]["low95"]), float(pairs["first_2"]["high95"])
    body = [f'<rect width="{w}" height="{h}" rx="14" fill="{NAVY}"/>',
            text(36, 50, "HOLDOUT · 48 MATH PROBLEMS · BASE AS REFERENCE", 13, LABEL, MONO, "600", spacing="1.4"),
            text(w - 36, 54, f"SwiftCut: {pct(saved)} fewer tokens", 27, HEAD, SERIF, anchor="end")]
    entries = [("Base", "base", BASEBAR), ("adaptive1", "adaptive1", BASEBAR),
               ("exact", "exact", BASEBAR), ("SwiftCut", "first_2", CUTBAR)]
    for i, (label, name, color) in enumerate(entries):
        y = 88 + 46 * i
        n = tokens(name)
        width = barmax * n / base_total
        weight = "700" if name == "first_2" else "normal"
        body += [text(36, y + 19, label, 17, "#ffffff", SANS, weight),
                 f'<rect x="{left}" y="{y + 3}" width="{width:.1f}" height="22" rx="3" fill="{color}"/>',
                 text(left + width + 12, y + 20, f"{n:,}", 16, "#ffffff", MONO, "600"),
                 text(w - 36, y + 20, f"{correct(name)}/48", 15, NOTE, MONO, anchor="end")]
    body += [text(w - 36, 80, "correct", 12, LABEL, MONO, anchor="end"),
             text(36, 290, f"Generated tokens on all 48 attempts, greedy decoding, 4,096-token cap, fixed Q3 backbone.", 14, NOTE),
             text(36, 312, f"SwiftCut 95% paired interval {pct(lo)} to {pct(hi)} · E27, E29", 14, NOTE)]
    return svg(w, h, "Holdout generated tokens: base, adaptive1, exact and SwiftCut on 48 math problems", body)


# ---------------------------------------------------------------- figure 2: where tokens were saved
def segments():
    w, h, left, scale = 900, 360, 190, 580 / 22564
    body = [f'<rect width="{w}" height="{h}" rx="14" fill="{PAPER}" stroke="{LINE}"/>',
            text(36, 46, "Where SwiftCut saved tokens", 25, INK, SERIF),
            text(36, 74, "Holdout generated tokens split at the closing </think> marker · all 48 pairs have a boundary", 14, MUTED),
            f'<rect x="36" y="92" width="14" height="14" rx="2" fill="{ACCENT}"/>', text(58, 104, "thinking", 14, INK),
            f'<rect x="140" y="92" width="14" height="14" rx="2" fill="{BASEBAR}"/>', text(162, 104, "remainder", 14, INK)]
    y = 126
    saved_think = 0
    for suite, label in (("gsm8k", "GSM8K · 24"), ("math500", "MATH-500 · 24")):
        bt, ct = tokens("base", suite, "thinking_tokens"), tokens("first_2", suite, "thinking_tokens")
        bn, cn = tokens("base", suite), tokens("first_2", suite)
        saved_think += bt - ct
        body += [text(36, y + 14, label, 15, INK, SANS, "700"),
                 text(w - 36, y + 14, f"−{bn - cn:,} tokens ({pct(1 - cn / bn)})", 15, GREEN, MONO, "700", "end")]
        for who, think, total in (("base", bt, bn), ("SwiftCut", ct, cn)):
            y += 26
            tw, rw = think * scale, (total - think) * scale
            body += [text(left - 12, y + 15, who, 14, MUTED, anchor="end"),
                     f'<rect x="{left}" y="{y}" width="{tw:.1f}" height="20" fill="{ACCENT}"/>',
                     f'<rect x="{left + tw:.1f}" y="{y}" width="{rw:.1f}" height="20" fill="{BASEBAR}"/>',
                     text(left + tw + rw + 10, y + 15, f"{total:,}", 14, INK, MONO)]
        y += 52
    total_saved = tokens("base") - tokens("first_2")
    assert (saved_think, total_saved) == (4290, 5167)
    body.append(text(36, h - 24, f"Thinking accounted for {saved_think:,} of the {total_saved:,} tokens saved. Math only; no other tasks measured. E27", 14, MUTED))
    return svg(w, h, "SwiftCut token savings split into thinking and remainder, by math suite", body)


# ---------------------------------------------------------------- figure 3: pipeline
def pipeline():
    w, h, bw, bh, gap = 900, 372, 256, 128, 26
    boxes = [
        ("01 · COMPARE", ["Diff Swift-Qwen4", "against Qwen4", f"{changed} attention matrices"], ACCENT),
        ("02 · EXTRACT", ["SVD of each difference", f"adaptive1: {directions['adaptive1']} directions", f"SwiftCut: {directions['first_2']} in {matrices['first_2']} matrices"], ACCENT),
        ("03 · CONTROL", ["Same quantized backbone", "for every variant", "greedy, 4,096-token cap"], ACCENT),
        ("04 · DISCOVER", [f"{len(variants)} variants", "× 24 math questions", "SwiftCut selected"], ORANGE),
        ("04 · HOLDOUT", ["48 fresh questions", "frozen plans", f"SwiftCut −{pct(float(pairs['first_2']['all_saved']))}"], GREEN),
        ("05 · BUILD", ["BF16 checkpoint", "with FP16 edits", "exports evaluated separately"], MUTED),
    ]
    x0 = (w - 3 * bw - 2 * gap) / 2
    body = [f'<rect width="{w}" height="{h}" rx="14" fill="{PAPER}" stroke="{LINE}"/>',
            '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            f'<path d="M0 0L10 5L0 10z" fill="{MUTED}"/></marker></defs>']
    pos = []
    for i, (head, lines, color) in enumerate(boxes):
        x, y = x0 + (i % 3) * (bw + gap), 34 + (i // 3) * (bh + 54)
        pos.append((x, y))
        body += [f'<rect x="{x:g}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="#ffffff" stroke="{LINE}"/>',
                 f'<rect x="{x:g}" y="{y}" width="6" height="{bh}" rx="3" fill="{color}"/>',
                 text(x + 22, y + 32, head, 13, color, MONO, "700", spacing="1.2")]
        for j, line in enumerate(lines):
            body.append(text(x + 22, y + 62 + 24 * j, line, 16 if j == 0 else 15, INK if j == 0 else MUTED, SANS, "600" if j == 0 else "normal"))
    for a, b in ((0, 1), (1, 2), (3, 4), (4, 5)):
        (xa, ya), (xb, _) = pos[a], pos[b]
        body.append(f'<path d="M{xa + bw + 3:g} {ya + bh / 2:g}H{xb - 4:g}" stroke="{MUTED}" stroke-width="2" marker-end="url(#a)"/>')
    (x2, y2), (x3, y3) = pos[2], pos[3]
    mid = y2 + bh + 27
    body.append(f'<path d="M{x2 + bw / 2:g} {y2 + bh + 3:g}V{mid:g}H{x3 + bw / 2:g}V{y3 - 4:g}" fill="none" '
                f'stroke="{MUTED}" stroke-width="2" marker-end="url(#a)"/>')
    return svg(w, h, "Experiment pipeline from checkpoint comparison to the SwiftCut build", body)


FIGURES = {"holdout.svg": holdout, "segments.svg": segments, "pipeline.svg": pipeline}


def main():
    check = "--check" in sys.argv[1:]
    stale = []
    OUT.mkdir(parents=True, exist_ok=True)
    for name, draw in FIGURES.items():
        content, path = draw(), OUT / name
        if check:
            if not path.exists() or path.read_text(encoding="utf8") != content:
                stale.append(name)
        else:
            path.write_text(content, encoding="utf8")
    if stale:
        sys.exit("stale README figures: " + ", ".join(stale) + " · run python tools/readme_figures.py")
    print(("Checked " if check else "Wrote ") + ", ".join(f"docs/figures/{n}" for n in FIGURES))


if __name__ == "__main__":
    main()
