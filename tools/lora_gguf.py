#!/usr/bin/env python3
"""Convert the SwiftCut PEFT adapter into a llama.cpp LoRA GGUF for Qwen4 GGUF bases.

llama.cpp's convert_lora_to_gguf.py applies the same row and column reordering as its
base converter. It still writes in_proj_qkv and in_proj_z as attn_qkv and attn_gate, but
Qwen4 GGUF bases fuse them into one attn_qkv_gate tensor ([qkv | gate] rows), so
llama.cpp refuses to load that file. This tool runs the official converter, then joins each
pair into one attn_qkv_gate adapter, keeping alpha / rank exact.

    python tools/lora_gguf.py --llama-cpp ~/llama.cpp --adapter ./SwiftCut-LoRA \
        --config ./qwen4-config --out swiftcut-v0.2.1-lora.gguf [--name NAME] [--base-gguf q3-00001.gguf ...]

--config is a folder holding the base model's config.json. --base-gguf checks every
adapter tensor against a base GGUF's header the way llama.cpp does at load time.
Requires numpy plus the converter's own dependencies (torch, transformers, safetensors).
"""
import argparse, json, os, subprocess, sys, tempfile
from pathlib import Path

import numpy as np


def header_shapes(path):
    """Tensor name -> [ne0, ne1, ...] from a GGUF header, without reading tensor data."""
    import struct
    with open(path, "rb") as f:
        rd = lambda fmt: struct.unpack("<" + fmt, f.read(struct.calcsize("<" + fmt)))
        if f.read(4) != b"GGUF":
            raise SystemExit(f"{path} is not a GGUF file")
        _, n_tensors, n_kv = rd("IQQ")
        string = lambda: f.read(rd("Q")[0])
        size = {0: 1, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 1, 10: 8, 11: 8, 12: 8}

        def skip(vt):
            if vt == 8:
                string()
            elif vt == 9:
                et, n = rd("IQ")
                for _ in range(n):
                    skip(et)
            else:
                f.read(size[vt])
        for _ in range(n_kv):
            string(); skip(rd("I")[0])
        out = {}
        for _ in range(n_tensors):
            name = string().decode(); nd = rd("I")[0]
            out[name] = list(rd("Q" * nd)); rd("IQ")
        return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--llama-cpp", required=True, type=Path, help="llama.cpp checkout with Qwen4 support")
    ap.add_argument("--adapter", required=True, type=Path, help="PEFT folder with adapter_config.json")
    ap.add_argument("--config", required=True, type=Path, help="folder with the base config.json")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--name", help="general.name to store (default: the converter's, from the folder name)")
    ap.add_argument("--base-gguf", nargs="*", type=Path, default=[], help="base GGUF shard(s) to check against")
    a = ap.parse_args()
    sys.path.insert(0, str(a.llama_cpp / "gguf-py"))
    import gguf
    from gguf import GGUFReader, GGUFWriter, GGUFValueType

    peft = json.loads((a.adapter / "adapter_config.json").read_text())
    alpha, rank = float(peft["lora_alpha"]), int(peft["r"])
    with tempfile.TemporaryDirectory() as tmp:
        split = Path(tmp) / "split.gguf"
        env_path = str(a.llama_cpp / "gguf-py")
        subprocess.run([sys.executable, str(a.llama_cpp / "convert_lora_to_gguf.py"), "--base", str(a.config),
                        "--outtype", "f32", "--outfile", str(split), str(a.adapter)],
                       check=True, env={**os.environ, "PYTHONPATH": env_path})
        r = GGUFReader(str(split))
        fields = {k: f for k, f in r.fields.items() if not k.startswith("GGUF.")}
        assert fields["general.type"].contents() == "adapter" and fields["adapter.type"].contents() == "lora"
        assert float(fields["adapter.lora.alpha"].contents()) == alpha
        # numpy views: lora_a is (rank, n_in); lora_b is (n_out, rank)
        pairs = {}
        for t in r.tensors:
            base, part = t.name.rsplit(".lora_", 1)
            pairs.setdefault(base, {})[part] = np.array(t.data, dtype=np.float32)
        arch = fields["general.architecture"].contents()

    text = json.loads((a.config / "config.json").read_text())
    text = text.get("text_config", text)
    value_dim = text["linear_num_value_heads"] * text["linear_value_head_dim"]
    qkv_dim = 2 * text["linear_num_key_heads"] * text["linear_key_head_dim"] + value_dim

    def delta(ab, r_):  # effective update in llama.cpp: (alpha / rank) * B @ A
        return (alpha / r_) * (ab["b"] @ ab["a"])

    empty = [b for b, ab in pairs.items() if not (np.abs(ab["a"]).max() > 0 and np.abs(ab["b"]).max() > 0)]
    if empty:
        raise SystemExit(f"{len(empty)} adapter weights are all zero, for example {empty[0]}")
    out, fused = {}, 0
    for base, ab in pairs.items():
        assert ab["a"].shape[0] == rank and ab["b"].shape[1] == rank, base
        if base.endswith((".attn_qkv.weight", ".attn_gate.weight")):
            continue
        out[base] = ab
    layers = sorted({b.split(".")[1] for b in pairs if b.endswith((".attn_qkv.weight", ".attn_gate.weight"))}, key=int)
    for bid in layers:
        q, g = pairs.get(f"blk.{bid}.attn_qkv.weight"), pairs.get(f"blk.{bid}.attn_gate.weight")
        parts = [(p, n) for p, n in ((q, qkv_dim), (g, value_dim)) if p is not None]
        new_rank = rank * len(parts)
        gain = np.float32(new_rank / rank)  # keeps (alpha / new_rank) * gain == alpha / rank; a power of two here
        assert gain in (1, 2)
        A = np.concatenate([p["a"] for p, _ in parts], axis=0)
        B = np.zeros((qkv_dim + value_dim, new_rank), dtype=np.float32)
        col = 0
        for p, rows in ((q, slice(0, qkv_dim)), (g, slice(qkv_dim, qkv_dim + value_dim))):
            if p is None:
                continue
            assert p["b"].shape[0] == rows.stop - rows.start
            B[rows, col:col + rank] = p["b"] * gain
            col += rank
        name = f"blk.{bid}.attn_qkv_gate.weight"
        out[name] = {"a": A, "b": B}
        want = np.zeros((qkv_dim + value_dim, A.shape[1]), dtype=np.float32)
        if q is not None:
            want[:qkv_dim] = delta(q, rank)
        if g is not None:
            want[qkv_dim:] = delta(g, rank)
        if not np.array_equal(delta(out[name], new_rank), want):
            raise SystemExit(f"Fused update differs from the split update in {name}")
        fused += 1

    w = GGUFWriter(str(a.out), arch)
    for k, f in fields.items():
        if k == "general.architecture":
            continue
        if k == "general.name" and a.name:
            w.add_name(a.name)
            continue
        vt = f.types[0]
        if vt == GGUFValueType.ARRAY:
            w.add_key_value(k, f.contents(), vt, f.types[-1])
        else:
            w.add_key_value(k, f.contents(), vt)
    for base in sorted(out, key=lambda n: (int(n.split(".")[1]), n)):
        w.add_tensor(base + ".lora_a", np.ascontiguousarray(out[base]["a"]))
        w.add_tensor(base + ".lora_b", np.ascontiguousarray(out[base]["b"]))
    w.write_header_to_file(); w.write_kv_data_to_file(); w.write_tensors_to_file(); w.close()
    print(f"Wrote {a.out}: {len(out)} adapted weights, {fused} attn_qkv_gate tensors fused, alpha {alpha:g}")

    if a.base_gguf:
        shapes = {}
        for p in a.base_gguf:
            shapes.update(header_shapes(p))
        bad = []
        for base, ab in out.items():
            ne_a = [ab["a"].shape[1], ab["a"].shape[0]]
            ne_b = [ab["b"].shape[1], ab["b"].shape[0]]
            m = shapes.get(base)
            if m is None:
                bad.append(f"{base} not in base")
            elif m[0] != ne_a[0] or m[1] != ne_b[1] or ne_a[1] != ne_b[0]:
                bad.append(f"{base} shape {m} vs a {ne_a} b {ne_b}")
        if bad:
            raise SystemExit("Base GGUF mismatch:\n" + "\n".join(bad))
        print(f"All {len(out)} adapted weights exist in the base GGUF with matching shapes")


if __name__ == "__main__":
    main()
