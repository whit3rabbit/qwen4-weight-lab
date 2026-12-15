"""Offline verification and paired summaries. Python 3.10+ standard library."""
import argparse
import csv
import gzip
import hashlib
import heapq
import json
import math
from pathlib import Path
import re
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / "evidence"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def rows(name):
    path = E / name
    opener = gzip.open if name.endswith(".gz") else open
    with opener(path, "rt", newline="", encoding="utf8") as stream:
        return list(csv.DictReader(stream))


def obj(name):
    return json.loads((E / name).read_text())


def flag(s):
    check(s in ("True", "False"), "invalid boolean")
    return s == "True"


def scan():
    original = gzip.decompress((E / "01-scan.csv.gz").read_bytes())
    check(hashlib.sha256(original).hexdigest() == obj("00-provenance.json")["sha256_full_scan_uncompressed"], "scan digest")
    pilot = rows("01-pilot.csv")
    a = rows("01-scan.csv.gz")
    check(len({(r["key"], r["expert"]) for r in a}) == len(a) == 11918, "scan keys")
    check(len(pilot) == 12 and all(r in a and not float(r["delta"]) for r in pilot), "pilot")
    changed = {r["key"]: r for r in a if float(r["delta"])}
    check(len(changed) == 130 and all("attn." in k for k in changed), "target set")
    print(f"E01  {len(a)} units, {len(changed)} changed. {sum(int(r['bytes']) for r in a)*2/2**30:.3f} GiB of planned reads.")
    return changed


def spectra(changed):
    a = rows("02-spectra.csv")
    s = rows("02-singular-values.csv.gz")
    entries = obj("02-manifest.json")["entries"]
    check(len(a) == len(s) == len(entries) == 130, "spectra length")
    cost, heap, ranks = [], [], [0]*130
    for i, (d, v, e) in enumerate(zip(a, s, entries)):
        check(d["key"] == v["key"] == e["key"] and e["id"] == i, "factor order")
        power = float(d["delta2"])
        check(math.isclose(power, float(changed[d["key"]]["delta"])**2, rel_tol=.0021), d["key"])
        cost.append(4*sum(e["shape"]))
        total = 0
        for j in range(1, 129):
            energy = float(v[f"s{j}"])**2
            total += energy
            if j & (j-1) == 0:
                check(math.isclose(total/power, float(d[f"r{j}"]), rel_tol=.0002), "spectrum mismatch")
        heap.append((-float(v["s1"])**2/cost[i], i, 1))
    heapq.heapify(heap)
    budget = sum(cost)
    while heap:
        _, i, j = heapq.heappop(heap)
        if cost[i] > budget:
            continue
        budget -= cost[i]
        ranks[i] += 1
        if j < 128:
            heapq.heappush(heap, (-float(s[i][f"s{j+1}"])**2/cost[i], i, j+1))
    for f in ("03-plans.json", "04-plans.json"):
        check(ranks == obj(f)["adaptive1"]["ranks"], f)
    print(f"E02–E03  {sum(bool(r) for r in ranks)} matrices, {sum(ranks)} directions, {(sum(cost)-budget)/2**20:.5f} MiB.")
    for k in ("r1","r16","r128","rounded128"):
        fit = sum(float(r["delta2"])*float(r[k]) for r in a)/sum(float(r["delta2"]) for r in a)
        print(f"  {k:12} {fit:.3%}")
    align = rows("03-alignment.csv")
    check(len(align) == 1485, "pair count")
    for family in ("linear_attn.out_proj", "self_attn.o_proj"):
        g = [r for r in align if r["family"] == family]
        print("E04", family, *(round(sum(float(r[k]) for r in g)/len(g), 5) for k in ("abs_output","shuffled_output")))
    prec = rows("03-precision.csv")
    check(len(prec) == 90, "precision rows")
    print("E04 merged r16", {r["fmt"]: round(float(r["fit"]), 5) for r in prec if r["rank"]=="16" and r["method"]=="merged"})
    layout = obj("03-layout.json")
    check(sum(r["match"] for r in layout) == 100, "layout")
    print("E06 matched GGUF matrices", sum(r["match"] for r in layout))


def trials(name, count, variants, reference):
    plans = obj("04-plans.json")
    label = name.split("-")[1].split(".")[0].replace("controlled", "control")
    inputs = rows(name)
    grades = rows("grades.csv")
    if label == "discovery":
        inputs += rows("04-controls-addendum.csv")
        grades += rows("controls-grades.csv")
        inputs += rows("04-strength-addendum.csv")
        grades += rows("strength-grades.csv")
        plans.update(obj("first2-plans.json"))
        plans.update(obj("extended-plans.json"))
        inputs += rows("04-extended.csv")
        grades += rows("extended-grades.csv")
        inputs += rows("04-first2-addendum.csv")
        grades += rows("first2-grades.csv")
        inputs += rows("04-directions-addendum.csv")
        grades += rows("directions-grades.csv")
    if label == "holdout":
        grades += rows("holdout-grades.csv")
    answers = {(x["name"], x["task"]): x for x in grades if x["experiment"] == label}
    check(len(answers)==count*variants, "answer coverage")
    groups = {}
    fixes = []
    for row in inputs:
        n = row["name"]
        q = (row["suite"], int(row["source_index"]))
        grade = answers[n, row["task"]]
        final = grade["final_number"].replace(",", "")
        expected = Decimal(grade["reference_number"].replace(",", ""))
        correct = bool(final and Decimal(final)==expected and not flag(row["cap"]))
        check(correct==flag(row["correct"]), f"score {label} {n} {q}")
        g = groups.setdefault(n, {})
        check(q not in g and int(row["tokens"]) > 0, f"duplicate or empty {n} {q}")
        if "plan_hash" in row:
            signature = hashlib.sha256(json.dumps(plans[n],sort_keys=True).encode()).hexdigest()[:16]
            check(signature == row["plan_hash"], f"plan drift {n}")
        check(not flag(row["cap"]) or not flag(row["correct"]), "cap marked correct")
        if row["correct"] != row["original_correct"]:
            fixes.append((n,q))
        g[q] = row
    check(fixes == ([("layer39_r1",("gsm8k",27))] if name=="03-controlled.csv" else []), "unexpected correction")
    check(len(groups)==variants and len(groups["base"])==count, name)
    check(all(g.keys()==groups["base"].keys() for g in groups.values()), "unpaired questions")
    ref = groups[reference]
    print(f"\n{name} vs {reference} | correct | tokens | joint | paired saving | all saving | thinking saving")
    for n,g in sorted(groups.items()):
        joint = [q for q in g if flag(g[q]["correct"]) and flag(ref[q]["correct"])]
        def total(data, keys, col="tokens"):
            return sum(float(data[q][col]) for q in keys)
        def saving(keys, col="tokens"):
            return 1-total(g,keys,col)/total(ref,keys,col)
        thought = [q for q in joint if g[q].get("thinking_tokens") and ref[q].get("thinking_tokens")]
        think = f"{saving(thought,'thinking_tokens'):.2%}" if thought else "—"
        print(f"{n:17} {sum(flag(r['correct']) for r in g.values()):2}/{count} {total(g,g):6.0f} {len(joint):4} {saving(joint):11.2%} {saving(g):12.2%} {think:12}")
    return groups


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference",default="base",help="Stage 4 comparison variant")
    args = parser.parse_args()
    for line in ((E/"SHA256SUMS").read_text()+"\n"+(E/"SHA256SUMS.controls").read_text()+"\n"+(E/"SHA256SUMS.strength").read_text()+"\n"+(E/"SHA256SUMS.directions").read_text()+"\n"+(E/"SHA256SUMS.first2").read_text()+"\n"+(E/"SHA256SUMS.extended").read_text()+"\n"+(E/"SHA256SUMS.holdout").read_text()).splitlines():
        if not line.strip():
            continue
        digest, name = line.split("  ",1)
        check(hashlib.sha256((E/name).read_bytes()).hexdigest()==digest, name)
    spectra(scan())
    pair = trials("03-pair.csv",20,2,"base")
    control = trials("03-controlled.csv",20,13,"base")
    discovery = trials("04-discovery.csv",24,58,args.reference)
    hold = trials("04-holdout.csv",48,4,"base")
    lock = obj("holdout-lock.json")
    check(lock["protocol"]=="6b9f049d43644d87" and lock["plans"].keys()==hold.keys(),"frozen selection")
    check(len(set(lock["question_hashes"]))==48,"unique holdout questions")
    for name,g in hold.items():
        check(all(r["plan_hash"]==lock["plans"][name] for r in g.values()), "confirmation plan")
    for earlier in (discovery,pair,control):
        check(hold["base"].keys().isdisjoint(earlier["base"]), "holdout overlap")
    for row in rows("holdout-pairs.csv"):
        g,b = hold[row["variant"]],hold[row["reference"]]
        keys = [k for k in g if row["suite"] in ("all",k[0])]
        joint = [k for k in keys if flag(g[k]["correct"]) and flag(b[k]["correct"])]
        check(len(keys)==int(row["completed"]) and len(joint)==int(row["joint"]), "holdout coverage")
        for subset,metric,col in [(keys,"all_saved","tokens"),(joint,"saved_fraction","tokens"),(joint,"thinking_saved","thinking_tokens")]:
            ratio = sum(float(g[k][col]) for k in subset)/sum(float(b[k][col]) for k in subset)
            check(abs(1-ratio-float(row[metric]))<1e-9,"holdout "+metric)
    check(not (set(pair["base"]) & set(control["base"])), "stage 3 overlap")
    check(not ((set(pair["base"]) | set(control["base"])) & set(discovery["base"])), "stage 4 overlap")
    for p in (ROOT/"notebooks").glob("*.ipynb"):
        for cell in json.loads(p.read_text())["cells"]:
            if cell["cell_type"]=="code":
                check(not cell["outputs"] and cell["execution_count"] is None, p.name)
                src="".join(cell["source"])
                if not src.startswith("%pip"):
                    compile(src,p.name,"exec")
    for p in ROOT.rglob("*.md"):
        for url in re.findall(r"\]\(([^)]+)\)",p.read_text()):
            if "://" not in url:
                check((p.parent/url.split("#")[0]).exists(),f"broken link {p} {url}")
    ref = discovery["adaptive1"]
    for family in ("random", "shuffle"):
        seeds = [discovery[f"{family}{i}"] for i in range(42,47)]
        means = {k:sum(int(g[k]["tokens"]) for g in seeds)/5 for k in ref}
        wins = sum(int(ref[k]["tokens"]) < means[k] for k in ref)
        ratio = 1 - sum(int(x["tokens"]) for x in ref.values())/sum(means.values())
        print(f"E12  {family} mean {sum(means.values()):,.1f} tokens, adaptive1 shorter on {wins}/24, savings {ratio:.2%}")
    bf = discovery["adaptive1_bf16"]
    diff = [int(ref[k]["tokens"])-int(bf[k]["tokens"]) for k in ref]
    print(f"E12  BF16 rounding saves {sum(diff)} vs adaptive1, shorter {sum(x>0 for x in diff)}, tied {diff.count(0)}, longer {sum(x<0 for x in diff)}")
    candidate = discovery["first_2"]
    ranks = obj("04-plans.json")
    check(ranks["first_2"]["ranks"] == [min(r,2) for r in ranks["adaptive1"]["ranks"]], "rank ceiling")
    check(sum(flag(x["cap"]) for g in discovery.values() for x in g.values()) == 9, "caps")
    for row in rows("direction-pairs.csv") + rows("first2-pairs.csv"):
        candidate = discovery[row["variant"]]
        ref = discovery[row["reference"]]
        keys = [k for k in candidate if row["suite"] in ("all", k[0])]
        a = [int(candidate[k]["tokens"]) for k in keys]
        b = [int(ref[k]["tokens"]) for k in keys]
        check(all(flag(candidate[k]["correct"]) and flag(ref[k]["correct"]) for k in keys), "paired grades")
        check(len(keys)==int(row["joint"]) and abs(1-sum(a)/sum(b)-float(row["saved_fraction"]))<1e-10,"direction pairs")
        check(sum(x<y for x,y in zip(a,b))==int(row["shorter"]) and sum(x>y for x,y in zip(a,b))==int(row["longer"]), "paired counts")
    one, high = discovery["first_2"], discovery["first_2_alpha_1.5"]
    diffs = {k:int(high[k]["tokens"])-int(one[k]["tokens"]) for k in one}
    check(sum(diffs.values())==106 and diffs["math500",239]==422, "scale comparison")
    check(sum(d<0 for d in diffs.values())==13 and sum(d>0 for d in diffs.values())==7, "scale wins")
    for family in ("random","shuffle"):
        totals = [sum(int(r["tokens"]) for r in discovery[f"first_2_{family}{i}"].values()) for i in range(42,47)]
        actual = sum(int(r["tokens"]) for r in one.values())
        check(actual < min(totals), "control comparison changed")
        print(f"E24 {family} mean {sum(totals)/5:,.1f}, first_2 savings {1-actual*5/sum(totals):.2%}")
    print("\nVerified 1884 measurements. Raw response extraction and live CUDA inference are outside this check.")


if __name__=="__main__":
    main()
