# -*- coding: utf-8 -*-
"""Gerçek ve uydurma gövde farkı (log-olasılık protokolü, `harf` kuralı, çekirdek küme).

Uydurma gövde yalnız üç kovada vardır (ad_cekimi, ad_yuva, ek_zinciri). Fark her tabakanın
içinde hesaplanır ve uydurma madde sayısıyla ağırlıklandırılır.

  python sonuclar/harf/gercek_uydurma.py                         # kova içi fark ve %95 aralık
  python sonuclar/harf/gercek_uydurma.py turkmorfbench_v3_tam.jsonl   # + gerçek kelimesi olmayan hücreler
"""
import json
import os
import random
import sys
from collections import defaultdict

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BURASI, "..", "..", "paket"))
from turkmorfbench import veri as V  # noqa: E402

B, TOHUM = 1000, 20260924


def fark(y, M, tabaka, dahil=lambda m: True, agirlik=None):
    """Tabakalı fark (puan) ve karşılığı bulunan uydurma madde sayısı."""
    t = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
    for i, m in enumerate(M):
        w = 1 if agirlik is None else agirlik[i]
        if w and (m["gercek"] or dahil(m)):
            h = t[tabaka(m)]
            k = 0 if m["gercek"] else 2
            h[k] += w * y[i]
            h[k + 1] += w
    es = [(d1 / n1 - d2 / n2, n2) for d1, n1, d2, n2 in t.values() if n1 and n2]
    n = sum(x[1] for x in es)
    return 100 * sum(f * k for f, k in es) / n, n


def main():
    C = V.yukle("cekirdek")
    kova = defaultdict(set)
    for m in C:
        kova[m["kova"]].add(bool(m["gercek"]))
    yer = [i for i, m in enumerate(C) if len(kova[m["kova"]]) == 2]
    M = [C[i] for i in yer]
    kume = [json.dumps(m.get("hucre") or m["govde"], ensure_ascii=False) for m in M]
    adlar = sorted(set(kume))
    r = random.Random(TOHUM)
    agir = []
    for _ in range(B):
        s = defaultdict(int)
        for k in r.choices(adlar, k=len(adlar)):
            s[k] += 1
        agir.append([s[k] for k in kume])
    gercekli = None
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf8") as f:
            gercekli = {tuple(m["hucre"]) for m in map(json.loads, f) if m.get("hucre") and m["gercek"]}
    with open(os.path.join(BURASI, "dogru.json"), encoding="utf8") as f:
        D = json.load(f)["modeller"]
    print("gerçek %d, uydurma %d madde" % (sum(m["gercek"] for m in M), sum(not m["gercek"] for m in M)))
    for ad, dizi in D.items():
        y = [int(dizi[i]) for i in yer]
        f, _ = fark(y, M, lambda m: m["kova"])
        q = sorted(fark(y, M, lambda m: m["kova"], agirlik=w)[0] for w in agir)
        s = "%-32s toplam %.1f · fark %4.1f [%4.1f; %4.1f]" % (
            ad, 100 * dizi.count("1") / len(C), f, q[int(.025 * B)], q[int(.975 * B) - 1])
        if gercekli:
            g, n = fark(y, M, lambda m: (m["kova"], m["hucre"][1]), lambda m: tuple(m["hucre"]) not in gercekli)
            s += " · gerçek kelimesiz hücre, son ses eşli %4.1f (n=%d)" % (g, n)
        print(s)


if __name__ == "__main__":
    main()
