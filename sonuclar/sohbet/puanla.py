"""Sohbet protokolü cevaplarını puanlar. v2 okuyucu yayımlanan tablodaki kuraldır; v1 (cevaptaki ilk harf) karşılaştırma için durur.
GPU gerekmez. Kullanım: python puanla.py [cevap dizini]  ->  <dizin>/ozet_v2.json"""
import glob, gzip, json, os, re, sys
from turkmorfbench import veri as V
from turkmorfbench.istatistik import kume_bootstrap, esli_fark
HARF = "ABCDEFGH"; TR = "A-Za-zÇĞİÖŞÜçğıöşüâîû"

def oku_v1(cevap, n):
    g = HARF[:n]; t = (cevap or "").strip().strip("*").strip()
    if len(t) == 1 and t.upper() in g: return g.index(t.upper())
    if t and t[0] in g and (len(t) == 1 or not t[1].isalpha()): return g.index(t[0])
    m = re.search(r"(?<![%s])([%s])(?![%s])" % (TR, g, TR), t)
    return g.index(m.group(1)) if m else None

ACIK = re.compile(r"(?:doğru\s+(?:cevap|yanıt|aday|seçenek|şık|biçim)|cevap|yanıt)\s*(?:şudur|budur|olan|ise)?\s*[:：]?\s*(?:\*\*)?\s*\(?([A-H])(?![%s])" % TR, re.I)
SIRA_SONU = re.compile(r"assistant|\nuser\n|\nmodel\n|<\|im_end\|>|<end_of_turn>")
def oku_v2(cevap, n):
    g = HARF[:n]; t = (cevap or "")
    m = SIRA_SONU.search(t)
    if m: t = t[:m.start()]          # şablon sızıntısı: modelin kendi sırası orada biter
    t = t.strip()
    yalin = t.strip("*").strip()
    if len(yalin) == 1 and yalin.upper() in g: return g.index(yalin.upper())
    satir = [x.strip().lstrip("-•* ").strip() for x in t.splitlines() if x.strip()]
    # şıkları tek tek inceleyen cevap mı? (birden çok satır farklı şık harfiyle başlıyor)
    liste = len({x[0] for x in satir if len(x) > 1 and x[0] in g and x[1] in ").:"}) >= 2
    # 1) cevap bir şık harfiyle başlıyor ve şık incelemesi değil
    ilk = yalin.splitlines()[0] if yalin else ""
    if yalin and yalin[0] in g and (len(yalin) == 1 or not yalin[1].isalpha()) and (not liste or ":" not in ilk):
        return g.index(yalin[0])
    # 2) açık cevap ifadesi (sonuncusu)
    hits = [m.group(1) for m in ACIK.finditer(t) if m.group(1) in g]
    if hits: return g.index(hits[-1])
    # 3) kalın yazılmış tek bir şık
    kalin = set(re.findall(r"\*\*\s*\(?([%s])[\)\.\*]" % g, t))
    if len(kalin) == 1 and not liste: return g.index(kalin.pop())
    # 4) son satırda tek bir şık
    if satir:
        m = set(re.findall(r"(?<![%s])([%s])\)" % (TR, g), satir[-1]))
        if len(m) == 1: return g.index(m.pop())
        # 5) açıklamadan sonra son satırda tek başına yazılan harf
        tek = satir[-1].strip("*_()[].: ")
        if len(tek) == 1 and tek in g: return g.index(tek)
    return None

M = V.yukle("cekirdek"); IDX = {m["kimlik"]: i for i, m in enumerate(M)}
KARMA = {k for k in {m["kova"] for m in M} if {m["gercek"] for m in M if m["kova"] == k} == {True, False}}
D = sys.argv[1] if len(sys.argv) > 1 else "sohbet_cikti"; sonuc = {}; dog = {}
for f in sorted(glob.glob(f"{D}/*.jsonl") + glob.glob(f"{D}/*.jsonl.gz")):
    ad = os.path.basename(f).split(".jsonl")[0]
    R = [json.loads(l) for l in (gzip.open(f, "rt", encoding="utf-8") if f.endswith(".gz") else open(f))]
    R = [r for r in R if r["kimlik"] in IDX]   # dosyalar 3.6 çekirdeğinin 1.836 cevabını taşır; bugünkü çekirdek puanlanır
    if len(R) != len(M): print("eksik", ad, len(R)); continue
    R.sort(key=lambda r: IDX[r["kimlik"]])
    for surum, oku in (("v1", oku_v1), ("v2", oku_v2)):
        sec = [oku(r["cevap"], len(M[IDX[r["kimlik"]]]["secenek"])) for r in R]
        d = [int(s == M[IDX[r["kimlik"]]]["altin_sira"]) for s, r in zip(sec, R)]
        dog[(ad, surum)] = d
        ga = kume_bootstrap(M, d, "hucre")
        # uydurma gövde yalnız üç kovada var; gerçek-uydurma karşılaştırması yalnız iki türü birlikte içeren kovalarda
        ger = [x for x, m in zip(d, M) if m["kova"] in KARMA and m["gercek"]]; non = [x for x, m in zip(d, M) if m["kova"] in KARMA and not m["gercek"]]
        sonuc.setdefault(ad, {})[surum] = {"oran": sum(d) / len(d), "ga": list(ga.ci), "okunamadi": sum(s is None for s in sec),
                                           "gercek": sum(ger) / len(ger), "nonce": sum(non) / len(non)}
for ad, r in sorted(sonuc.items(), key=lambda x: -x[1]["v2"]["oran"]):
    a, b = r["v1"], r["v2"]
    print(f"{ad:32s} v1 {100*a['oran']:5.1f} (okn {a['okunamadi']:4d})   v2 {100*b['oran']:5.1f} [{100*b['ga'][0]:.1f}–{100*b['ga'][1]:.1f}] (okn {b['okunamadi']:4d})  gerçek {100*b['gercek']:.1f} nonce {100*b['nonce']:.1f}")
if ("Erk_Law", "v2") in dog:
    for ad in sonuc:
        if ad == "Erk_Law": continue
        e = esli_fark(M, dog[(ad, "v2")], dog[("Erk_Law", "v2")], "hucre")
        sonuc[ad]["v2"]["erklaw_eksi_bu"] = e
json.dump(sonuc, open(f"{D}/ozet_v2.json", "w"), ensure_ascii=False, indent=1)
