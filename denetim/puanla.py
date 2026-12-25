# -*- coding: utf-8 -*-
"""Denetçi dosyalarını altınla karşılaştırır.

Kullanım: python denetim/puanla.py denetci1.xlsx [denetci2.xlsx ...]  ->  rapor.json

Uyum = denetçinin seçtiği aday altınla aynı. “birden çok”, “hiçbiri” ve “emin değilim”
uyumsuz sayılır ve itiraz listesine girer. Boş bırakılan maddeler paydaya girmez, sayısı yazılır.
"""
import collections
import json
import math
import sys

from paket_uret import ornekle

ORNEK = {i: (m, s) for i, m, s in ornekle()}
DIGER = ("birden çok", "hiçbiri", "emin değilim")


def wilson(k, n, z=1.96):
    p = k / n
    o = (p + z * z / (2 * n)) / (1 + z * z / n)
    y = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(max(0, o - y), 4), round(min(1, o + y), 4)]


def oku(yol):
    from openpyxl import load_workbook
    cev = {}
    for r in load_workbook(yol, read_only=True)["Denetim"].iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        no, karar, nt = int(r[0]), str(r[10] or "").strip(), str(r[11] or "").strip()
        m, s = ORNEK[no]
        if str(r[1]) != m["govde"]:
            sys.exit("%s: %d numaralı satır örneklemle eşleşmiyor" % (yol, no))
        if not karar:
            continue
        if karar in DIGER:
            cev[no] = (karar, nt)
        elif len(karar) == 1 and karar in "ABCDE"[:len(s)]:
            cev[no] = (s["ABCDE".index(karar)], nt)
        else:
            sys.exit("%s: %d numaralı satırda geçersiz karar %r" % (yol, no, karar))
    return cev


def denetciler_arasi(a, b):
    """Seçilen şıkta uyum; şans payı madde başına 1/şık sayısıdır (şık sırası rastgele)."""
    ort = [k for k in a if k in b]
    po = sum(a[k][0] == b[k][0] for k in ort) / len(ort)
    pe = sum(1 / len(ORNEK[k][1]) for k in ort) / len(ort)
    return {"n": len(ort), "uyum": round(po, 4), "sans_duzeltmeli_uyum": round((po - pe) / (1 - pe), 4)}


def main(yollar):
    D = {y: oku(y) for y in yollar}
    rapor = {"madde": len(ORNEK), "denetci": {}, "itiraz": []}
    for i, (y, c) in enumerate(D.items(), 1):
        if not c:
            sys.exit("%s: hiç karar yok" % y)
        kova = collections.defaultdict(list)
        for no, (karar, _) in c.items():
            m = ORNEK[no][0]
            kova[m["kova"] + ("" if m["gercek"] else " (uydurma)")].append(karar == m["altin"])
        k = sum(sum(v) for v in kova.values())
        rapor["denetci"]["D%d" % i] = {
            "yanit": len(c), "bos": len(ORNEK) - len(c), "uyum": round(k / len(c), 4), "ga95": wilson(k, len(c)),
            "kova": {a: "%d/%d" % (sum(v), len(v)) for a, v in sorted(kova.items())}}
    ad = list(D)
    for i in range(len(ad)):
        for j in range(i + 1, len(ad)):
            rapor.setdefault("denetciler_arasi", {})["D%d-D%d" % (i + 1, j + 1)] = denetciler_arasi(D[ad[i]], D[ad[j]])
    for no, (m, s) in ORNEK.items():
        k = {"D%d" % (i + 1): D[y][no] for i, y in enumerate(ad) if no in D[y]}
        if any(v[0] != m["altin"] for v in k.values()):
            rapor["itiraz"].append({"no": no, "kimlik": m["kimlik"], "kova": m["kova"], "govde": m["govde"],
                                    "gorev": m["gorev"], "secenek": s, "altin": m["altin"],
                                    "kararlar": {a: {"karar": v[0], "not": v[1]} for a, v in k.items()}})
    json.dump(rapor, open("rapor.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rapor.items() if k != "itiraz"}, ensure_ascii=False, indent=1))
    print("itiraz edilen madde: %d (rapor.json)" % len(rapor["itiraz"]))


if __name__ == "__main__":
    main(sys.argv[1:])
