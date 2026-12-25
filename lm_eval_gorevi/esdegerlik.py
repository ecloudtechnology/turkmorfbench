"""Aynı modelde referans puanlayıcı (turkmorfbench.olcum) ile harness görevini madde madde karşılaştırır.

    python lm_eval_gorevi/esdegerlik.py <model> [cihaz]      # turkmorfbench ve lm_eval[hf] kurulu olmalı

float32 ile koşar; BOS iki tarafta da jetonlayıcının varsayılanıdır.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from turkmorfbench import olcum, veri

D = os.path.dirname(os.path.abspath(__file__))
model = sys.argv[1]
cihaz = sys.argv[2] if len(sys.argv) > 2 else "cpu"

# Harness önce koşar: kurulum ya da ağ hatası uzun referans döngüsünden sonra değil, başta görülür.
out = tempfile.mkdtemp()
r = subprocess.run([sys.executable, "-m", "lm_eval", "run", "--model", "hf",
                    "--model_args", "pretrained=%s,dtype=float32" % model, "--tasks", "turkmorfbench",
                    "--include_path", D, "--device", cihaz, "--batch_size", "1", "--log_samples",
                    "--output_path", out], capture_output=True, text=True)
if r.returncode:
    sys.exit("lm_eval hata verdi:\n" + r.stderr[-3000:])
H = {}
with open(glob.glob(out + "/**/samples_turkmorfbench_*.jsonl", recursive=True)[0], encoding="utf8") as f:
    for s in map(json.loads, f):
        d = s["doc"]
        H[d["kimlik"]] = ([float(x[0]) / len(c) for x, c in zip(s["filtered_resps"], d["secenek"])],
                          s["acc"], d["altin_sira"])

y = olcum.Yerel.__new__(olcum.Yerel)
y.torch = torch
y.tok = AutoTokenizer.from_pretrained(model)
y.model = AutoModelForCausalLM.from_pretrained(model, dtype=torch.float32).to(cihaz).eval()
ref = {}
M = veri.yukle("cekirdek")
for i, m in enumerate(M):
    onek = olcum.ISTEM % (m["govde"], "")
    ref[m["kimlik"]] = [y.olasilik(onek, c) for c in m["secenek"]]
    if i % 300 == 0:
        print("referans %d/%d" % (i, len(M)), file=sys.stderr, flush=True)
if set(H) != set(ref):
    sys.exit("madde kümeleri farklı: harness %d, referans %d" % (len(H), len(ref)))


def sec(v):
    return max(range(len(v)), key=v.__getitem__)


fark = [k for k in ref if sec(ref[k]) != sec(H[k][0])]
rapor = {
    "model": model, "n": len(ref),
    "acc_referans": sum(sec(ref[k]) == H[k][2] for k in ref) / len(ref),
    "acc_harness": sum(H[k][1] for k in H) / len(H),
    "secim_farkli": len(fark),
    "puani_farkli_madde": sum(any(abs(a - b) > 1e-3 for a, b in zip(ref[k], H[k][0])) for k in ref),
    "en_buyuk_puan_farki": max(abs(a - b) for k in ref for a, b in zip(ref[k], H[k][0])),
    "farkli_maddeler": fark[:50],
}
with open(os.path.join(D, "esdeger_%s.json" % model.strip("/").replace("/", "__")), "w", encoding="utf8") as f:
    json.dump(rapor, f, ensure_ascii=False, indent=1)
print(json.dumps(rapor, ensure_ascii=False))
