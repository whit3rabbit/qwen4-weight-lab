"""Build a self-contained article from the fixed evidence tables. Python 3.10+."""
from pathlib import Path
import csv
import json
import html
import re
import sys
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/whit3rabbit/qwen4-weight-lab"
REV = "b9a0a022eab9d678abdb46de7bbfb5291cc04d0e"
SOURCE = f"{REPO}/blob/{REV}"
FILES = {
    "27":"04-holdout.csv","28":"holdout-grades.csv","29":"holdout-pairs.csv","30":"SHA256SUMS.holdout",
    "24": "04-extended.csv", "25": "extended-grades.csv", "26": "SHA256SUMS.extended",
    "21": "04-first2-addendum.csv", "22": "first2-pairs.csv", "23": "SHA256SUMS.first2",
    "18": "04-directions-addendum.csv", "19": "direction-pairs.csv", "20": "SHA256SUMS.directions",
    "00": "00-provenance.json", "01": "01-scan.csv.gz",
    "02": "02-spectra.csv", "03": "02-singular-values.csv.gz",
    "04": "03-precision.csv", "05": "03-pair.csv", "06": "03-layout.json",
    "07": "03-controlled.csv", "08": "grades.csv", "09": "04-plans.json",
    "12": "04-controls-addendum.csv", "13": "controls-grades.csv", "14": "SHA256SUMS.controls",
    "15": "04-strength-addendum.csv", "16": "strength-grades.csv", "17": "SHA256SUMS.strength",
    "10": "04-discovery.csv", "11": "SHA256SUMS",
}


def rows(name):
    with (ROOT / "evidence" / name).open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def dataset(eid, expected, variants):
    groups = defaultdict(dict)
    for r in rows(FILES[eid]):
        k = (r["suite"], int(r["source_index"]))
        dest = groups[r["name"]]
        assert k not in dest
        dest[k] = r
    assert len(groups) == variants and len(next(iter(groups.values()))) == expected
    assert all(g.keys() == next(iter(groups.values())).keys() for g in groups.values())
    return groups


def total(g, field="tokens"):
    return sum(int(float(r[field])) for r in g.values())


def cite(match):
    i = match[1]
    return f'<a class="ref" href="{SOURCE}/evidence/{FILES[i]}" title="{FILES[i]}">E{i}</a>'


def table(headers, data, caption):
    th = "".join(f'<th scope="col">{x}</th>' for x in headers)
    body = []
    for first, *values in data:
        td = "".join(f"<td>{x}</td>" for x in values)
        body.append(f'<tr><th scope="row">{first}</th>{td}</tr>')
    return (f'<div class="scroll" tabindex="0"><table><caption>{caption}</caption>'
            f'<thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table></div>')


def bars(data, maxval, label):
    return '<div class="bars" role="group" aria-label="'+label+'">' + "".join(
        f'<div class="bar {style}"><span>{name}</span><div><i style="width:{value/maxval*100:.3f}%"></i></div><b>{text}</b></div>'
        for name, value, text, style in data) + '</div>'


def main():
    data = dataset("10", 24, 18)
    additions = dataset("12", 24, 4)
    assert data.keys().isdisjoint(additions.keys())
    assert all(g.keys() == data["base"].keys() for g in additions.values())
    data.update(additions)
    strengths = dataset("15",24,3)
    assert data.keys().isdisjoint(strengths.keys())
    assert all(g.keys() == data["base"].keys() for g in strengths.values())
    data.update(strengths)
    directions = dataset("18",24,13)
    assert data.keys().isdisjoint(directions.keys())
    assert all(g.keys() == data["base"].keys() for g in directions.values())
    data.update(directions)
    followup = dataset("21",24,5)
    assert data.keys().isdisjoint(followup.keys())
    assert all(g.keys() == data["base"].keys() for g in followup.values())
    data.update(followup)
    extended = dataset("24",24,15)
    assert data.keys().isdisjoint(extended.keys())
    assert all(g.keys() == data["base"].keys() for g in extended.values())
    data.update(extended)
    matched = []
    for n in ["base","first_2"] + [f"first_2_{f}{i}" for f in ("random","shuffle") for i in range(42,47)]:
        v = total(data[n])
        label = n.removeprefix("first_2_")
        if any(r["cap"]=="True" for r in data[n].values()):
            label += "*"
        matched.append((label,v,f"{v:,}","warm" if n=="first_2" else "gray" if n=="base" else ""))
    two = []
    for label in ["0.75","1","1.125","1.25","1.5","BF16"]:
        name = "first_2" if label=="1" else "first_2_bf16" if label=="BF16" else "first_2_alpha_"+label
        g = data[name]
        assert all(r["correct"]=="True" for r in g.values())
        v = total(g)
        two.append((label,v,f"{v:,}","warm" if label=="BF16" else ""))
    tiers = []
    for n in ("base","selected1","first_2","first_3","adaptive1","after_2"):
        count = total(data[n])
        assert all(x["correct"] == "True" for x in data[n].values())
        tiers.append((n,count,f"{count:,}","gray" if n=="base" else "warm" if n=="first_2" else ""))
    assert total(data["alpha_1.75"]) == 13849
    screened = dataset("07", 20, 13)
    pair = dataset("05", 20, 2)
    base, patch = data["base"], data["adaptive1"]
    assert all(x["correct"]=="True" for g in (base,patch) for x in g.values())
    assert (total(base),total(patch)) == (13132,11224)
    assert (total(base,"thinking_tokens"),total(patch,"thinking_tokens")) == (8055,6542)
    hold = dataset("27",48,4)
    assert sum(len(g) for d in [pair,screened,data,hold] for g in d.values())==1884
    segments=[]
    for suite,label in (("gsm8k","GSM8K"),("math500","MATH-500"),("all","Combined")):
        def counts(name):
            items=[v for k,v in hold[name].items() if suite in ("all",k[0])]
            assert len(items)==(48 if suite=="all" else 24)
            assert all(0<=float(v["thinking_tokens"])<=int(v["tokens"]) for v in items)
            t=sum(int(v["tokens"]) for v in items)
            h=sum(int(float(v["thinking_tokens"])) for v in items)
            return t,h,t-h
        b,v=counts("base"),counts("first_2")
        segments.append([label]+[f"{x:,} → {y:,} ({1-y/x:.2%})" for x,y in zip(b,v)])
    assert b==(27884,16458,11426) and v==(22717,12168,10549)
    confirmation=[]
    for n in ["base","adaptive1","exact","first_2"]:
        v=total(hold[n])
        confirmation.append((n,v,f"{v:,}","gray" if n=="base" else "warm" if n=="first_2" else ""))
    spectrum = rows(FILES["02"])
    assert len(spectrum)==130
    by_family = defaultdict(float)
    for r in spectrum:
        by_family[r["family"]] += float(r["delta2"])
    power = sum(by_family.values())
    energy = [(k,100*v/power,f"{v/power:.2%}","" if k.startswith("linear") else "gray")
              for k,v in sorted(by_family.items(),key=lambda x:-x[1])]
    ranking = []
    for r in [1,2,4,8,16,32,64,128]:
        val = sum(float(x["delta2"])*float(x[f"r{r}"]) for x in spectrum)/power
        ranking.append((str(r),val,f"{val:.2%}",""))
    plans = json.loads((ROOT/"evidence"/FILES["09"]).read_text())
    ranks = plans["adaptive1"]["ranks"]
    assert sum(ranks)==119 and sum(r>0 for r in ranks)==71
    tiles = []
    for i,(r,rank) in enumerate(zip(spectrum,ranks)):
        title=html.escape(f'Layer {r["layer"]} · {r["family"]} · rank {rank}')
        tiles.append(f'<span class="rank r{rank}" title="{title}" aria-label="{title}">{rank}</span>')
    groups = []
    def order(k):
        return int(base[k]["tokens"])-int(patch[k]["tokens"])
    assert sum(order(k)>0 for k in base)==17
    for suite,name in [("gsm8k","GSM8K"),("math500","MATH-500 subset")]:
        keys = sorted((k for k in base if k[0]==suite),key=order,reverse=True)
        assert len(keys)==12
        b = sum(int(base[k]["tokens"]) for k in keys)
        a = sum(int(patch[k]["tokens"]) for k in keys)
        items = []
        for k in keys:
            d = order(k)
            width = abs(d)/max(abs(order(j)) for j in base)*50
            color = "gain" if d>0 else "loss" if d<0 else "tie"
            start = 50-width if d<0 else 50
            title = f'{name} #{k[1]} · {base[k]["tokens"]} → {patch[k]["tokens"]} tokens'
            items.append(f'<div class="difference {color}" title="{title}"><span>#{k[1]}</span><div><i style="left:{start:.3f}%;width:{width:.3f}%"></i></div><b>{d:+d}</b></div>')
        groups.append(f'<div><h3>{name}</h3><p>{b:,} → {a:,} tokens · {1-a/b:.2%} saved</p>{"".join(items)}</div>')
    summary = []
    for n in sorted(data,key=lambda n:total(data[n])):
        g=data[n]
        success=[k for k in base if g[k]["correct"]=="True"]
        joint=1-sum(int(g[k]["tokens"]) for k in success)/sum(int(base[k]["tokens"]) for k in success)
        summary.append((n,f'{len(success)}/24',f'{total(g):,}',f'{1-total(g)/total(base):.2%}',f'{joint:.2%}'))
    controls = []
    for name in ["adaptive1","adaptive1_bf16"] + [f"{f}{i}" for f in ("random","shuffle") for i in range(42,47)]:
        g = data[name]
        change = 100*(1-total(g)/total(base))
        style = "loss" if change<0 else "gain"
        left = 50 + min(0,change)*2.5
        mark = "*" if any(r["correct"]!="True" for r in g.values()) else ""
        controls.append(f'<div class="difference {style}"><span>{name}{mark}</span><div><i style="left:{left:.3f}%;width:{abs(change)*2.5:.3f}%"></i></div><b>{change:+.2f}%</b></div>')
    assert total(data["adaptive1_bf16"]) == 10887
    assert total(data["adaptive1_bf16"],"thinking_tokens") == 5727
    assert sum(total(data[f"random{i}"]) for i in range(42,47)) == 62133
    assert sum(total(data[f"shuffle{i}"]) for i in range(42,47)) == 61402
    scale=[]
    for name,n in zip(["−1","−0.5","0","0.25","0.5","0.75","1","1.25","1.5","1.75*","2"],
                      ["alpha_-1","alpha_-0.5","base","alpha_0.25","alpha_0.5","alpha_0.75","adaptive1","alpha_1.25","alpha_1.5","alpha_1.75","alpha_2"]):
        v=total(data[n])
        scale.append((name,v,f"{v:,}","warm" if name.startswith("−") else "gray" if name=="0" else ""))
    screenrows=[]
    for n in ("base","exact","adaptive1","adaptive16","all_r128","late_r1","layer39_r1","random_r1"):
        g=screened[n]
        screenrows.append((n,f"{total(g):,}",f"{1-total(g)/total(screened['base']):.2%}",
                           f"{1-total(g,'thinking_tokens')/total(screened['base'],'thinking_tokens'):.2%}"))
    values = dict(segments=table(["Math suite","All generated","Thinking segment","Remainder"],segments,"Holdout · base → first_2 (percent saved)"),confirmation=bars(confirmation,28000,"Holdout tokens across all 48 attempts"),matched=bars(matched,16000,"Matched control token totals"),followup=bars(two,14000,"Tokens by first_2 strength and rounding"),tiers=bars(tiers,14000,"Generated tokens by retained directions"),controls="".join(controls),repo=REPO,source=SOURCE,revision=REV,per_question="".join(groups),
                  energy=bars(energy,45,"Share of squared change by projection family"),
                  rank_fit=bars(ranking,.35,"Fraction of change reconstructed at each fixed rank"),
                  allocation="".join(tiles),strength=bars(scale,21000,"Total generated tokens per alpha"),
                  screen=table(["Variant","Tokens","Saved","Thinking saved"],screenrows,"Stage 3 · selected variants, 20 questions each"),
                  results=table(["Variant","Correct","Tokens","All saved","Joint saved"],summary,"Stage 4 · 24 questions per variant"))
    text=(ROOT/"paper/article.html").read_text()
    text=re.sub(r"\{\{([a-z_]+)\}\}",lambda m:values[m[1]],text)
    text=re.sub(r"\[E(\d\d)\]",cite,text)
    assert "{{" not in text
    target=ROOT/"docs/index.html"
    if "--check" in sys.argv:
        if target.read_text()!=text:
            raise SystemExit("Run python tools/render_paper.py and commit docs/index.html")
    else:
        target.write_text(text,encoding="utf8")
    print("Verified article with",len(summary),"discovery variants and",len(tiles),"projection ranks.")


if __name__=="__main__":
    main()
