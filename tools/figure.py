"""Regenerate the strength figure from the recorded rows."""
import csv
from pathlib import Path

root = Path(__file__).resolve().parents[1]
labels = ["alpha_-1","alpha_-0.5","base","alpha_0.25","alpha_0.5","alpha_0.75","adaptive1","alpha_1.25","alpha_1.5","alpha_1.75","alpha_2"]
with (root/"evidence/04-discovery.csv").open() as stream:
    rows = list(csv.DictReader(stream))
with (root/"evidence/04-strength-addendum.csv").open() as stream:
    rows.extend(csv.DictReader(stream))
values = [sum(int(x["tokens"]) for x in rows if x["name"]==k) for k in labels]
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 551" role="img">',
       '<title>Generated tokens by adaptive1 strength on 24 discovery questions</title>',
       '<rect width="900" height="551" fill="#101d31" rx="16"/>',
       '<g font-family="system-ui,sans-serif" fill="#eff5ff">',
       '<text x="32" y="41" font-size="24" font-weight="bold">How much does the sign of the edit matter?</text>',
       '<text x="32" y="70" font-size="16" fill="#bdcbe0">Total generated tokens · 24 questions per scale · one cap at 1.75 included</text>']
for i,(name,n) in enumerate(zip(labels,values)):
    y=96+37*i
    w=n/35
    label={"base":"0  (base)","adaptive1":"1  (adaptive1)"}.get(name,name.split("_")[-1])
    color="#fbb579" if i<2 else "#98adc8" if i==2 else "#57dfc6"
    svg.extend([f'<text x="144" y="{y+17}" font-size="16" text-anchor="end">{label}</text>',
                f'<rect x="162" y="{y}" width="{w:.2f}" height="22" rx="3" fill="{color}"/>',
                f'<text x="{173+w:.2f}" y="{y+17}" font-size="16">{n:,}</text>'])
x=162+values[2]/35
svg += [f'<path d="M{x:.2f} 88v413" stroke="#ffffff" stroke-dasharray="4 4" opacity=".7"/>',
        '<text x="32" y="530" font-size="15" fill="#bdcbe0">E10 + E15 · 12 GSM8K + 12 MATH-500 · dotted line marks the unmodified base</text></g></svg>']
(root/"docs/strength.svg").write_text("\n".join(svg)+"\n")
