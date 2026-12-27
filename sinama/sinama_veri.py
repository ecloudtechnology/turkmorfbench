"""Yayımlanan çekirdeğin biçim denetimi: altınlarda bulunmaması gereken örüntüler."""
import json
import os
import re
import sys

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
M = json.load(open(os.path.join(KOK, "paket", "turkmorfbench", "veri", "cekirdek.json"), encoding="utf8"))["maddeler"]
SIRA = json.load(open(os.path.join(KOK, "kural_motoru", "cekirdek_kimlik.json"), encoding="utf8"))
D = json.load(open(os.path.join(KOK, "kural_motoru", "sozluk_duzeltme.json"), encoding="utf8"))
AD = ("ad_cekimi", "ad_yuva", "ek_zinciri", "yapim_eki", "istisna_birlesik_isim")
SINAMA = [
    ("çekirdek dondurulmuş sırayla aynı", [m["kimlik"] for m in M] == SIRA),
    ("altın şıkların içinde ve sırası doğru", all(m["secenek"][m["altin_sira"]] == m["altin"] for m in M)),
    ("şıklar farklı, en az üç", all(len(set(m["secenek"])) == len(m["secenek"]) >= 3 for m in M)),
    ("ünsüzden sonra ğ yok", not [m for m in M if re.search("[bcçdfghjklmnprsştvyz]ğ", m["altin"])]),
    ("çokluk ekinin ünlüsü düşmüyor", not [m for m in M if re.search("l[ae]rn[ae]", m["altin"])]),
    ("kapsam dışı gövde yok", not [m for m in M if m["gercek"] and m["kova"] in AD and m["govde"] in D["disarida"]]),
    ("iyelikli yer adı yok", not [m for m in M if m["kova"] == "istisna_ozel_ad" and m["govde"] in D["yer_adi_disarida"]]),
]
for ad, ok in SINAMA:
    print("  %s %s" % ("ok " if ok else "DÜŞTÜ", ad))
print("VERİ SINAMASI: geçen %d / %d" % (sum(o for _, o in SINAMA), len(SINAMA)))
sys.exit(0 if all(o for _, o in SINAMA) else 1)
