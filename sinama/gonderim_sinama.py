# -*- coding: utf-8 -*-
"""Gönderim doğrulayıcısı: yayımlanan sohbet sonuçlarını yeniden üretmeli, bozuk gönderimi reddetmeli."""
import gzip, json, os, sys, tempfile, time
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(KOK, "paket"))
from turkmorfbench import gonderim, sohbet, veri

S = os.path.join(KOK, "sonuclar", "sohbet")
OZET = json.load(open(os.path.join(S, "ozet.json"), encoding="utf8"))["modeller"]
KUNYE = dict.fromkeys(gonderim.ZORUNLU, "x")


def klasor(satirlar, protokol, **ek):
    d = tempfile.mkdtemp()
    json.dump(dict(KUNYE, protokol=protokol, **ek), open(os.path.join(d, "model.json"), "w"))
    with open(os.path.join(d, "cikti.jsonl"), "w", encoding="utf8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in satirlar)
    return d


for ad, o in OZET.items():
    R = [json.loads(s) for s in gzip.open(os.path.join(S, ad + ".jsonl.gz"), "rt", encoding="utf8")]
    r, h = gonderim.dogrula(klasor([{"kimlik": x["kimlik"], "cevap": x["cevap"]} for x in R], "sohbet"))
    assert not h, (ad, h[:3])
    for a, b in ((r["dogruluk"], o["oran"]), (r["ga95"][0], o["ga"][0]), (r["ga95"][1], o["ga"][1]),
                 (r["gercek_govde"], o["gercek"]), (r["uydurma_govde"], o["nonce"])):
        assert abs(a - b) < 1e-9, (ad, a, b)
    assert r["okunamadi"] == o["okunamadi"], ad
    # 3.6 çekirdeğiyle koşulanlarda 58, 3.10 çekirdeğiyle koşulanlarda 0
    assert r["atlanan_eski_madde"] == len({x["kimlik"] for x in R} & set(veri.cikarilan())) and r["atlanan_eski_madde"] in (0, 58), ad
# 3.6 çekirdeğiyle alınmış dosya ile yalnız bugünkü maddeleri taşıyan dosya aynı sonucu verir
_v = veri.cikarilan()
_a = gonderim.dogrula(klasor([{"kimlik": x["kimlik"], "cevap": x["cevap"]} for x in R], "sohbet"), b=200)[0]
_b = gonderim.dogrula(klasor([{"kimlik": x["kimlik"], "cevap": x["cevap"]} for x in R if x["kimlik"] not in _v], "sohbet"), b=200)[0]
assert _a.pop("atlanan_eski_madde") == 58 and _b.pop("atlanan_eski_madde") == 0 and _a == _b
print("sohbet: %d yayımlanmış sonuç birebir üretildi" % len(OZET))

M = veri.yukle("cekirdek")
tam = [{"kimlik": m["kimlik"], "logp": [(-1.0 if i == m["altin_sira"] else -9.0) * len(c)
                                         for i, c in enumerate(m["secenek"])]} for m in M]
r, h = gonderim.dogrula(klasor(tam, "harf"), b=200)
assert not h and r["dogruluk"] == 1.0


def lm_satir(m, logp, on="", secenek=None):
    s = secenek or m["secenek"]
    return {"doc": dict(m, secenek=s), "filtered_resps": [[str(x), "False"] for x in logp],
            "arguments": {"gen_args_%d" % i: {"arg_0": on + "Kelime: %s\nÇekimli biçim:" % m["govde"], "arg_1": " " + c}
                          for i, c in enumerate(s)}}


lm = [lm_satir(m, t["logp"]) for m, t in zip(M, tam)]
assert gonderim.dogrula(klasor(lm, "harf"), b=200)[0]["dogruluk"] == 1.0
ilk = lambda **ek: klasor([dict(tam[0], **ek)] + tam[1:], "harf")
n0 = len(tam[0]["logp"])
ters = [lm_satir(m, t["logp"][::-1], secenek=m["secenek"][::-1]) for m, t in zip(M, tam)]
ornekli = [lm_satir(m, t["logp"], on="Kelime: ev\nÇekimli biçim: evler\n\n") for m, t in zip(M, tam)]


def ham(icerik, ad="cikti.jsonl", kunye=None):
    d = klasor([], "harf")
    os.remove(os.path.join(d, "cikti.jsonl"))
    open(os.path.join(d, ad), "wb").write(icerik)
    if kunye is not None:
        open(os.path.join(d, "model.json"), "w").write(kunye)
    return d


gz = gzip.compress(b"".join(json.dumps(r).encode() + b"\n" for r in tam))
bozuk = {
    "eksik madde": klasor(tam[:-1], "harf"),
    "yinelenen madde": klasor(tam + tam[:1], "harf"),
    "bilinmeyen kimlik": klasor(tam[:-1] + [{"kimlik": "yok", "logp": [0, 0]}], "harf"),
    "liste kimlik": ilk(kimlik=[1]),
    "eksik şık": ilk(logp=[0.0]),
    "sonsuz puan": ilk(logp=[float("nan")] * n0),
    "mantıksal puan": ilk(logp=[True] * n0),
    "pozitif puan": ilk(logp=[5.0] * n0),
    "aşırı büyük sayı": ilk(logp=[-10 ** 400] * n0),
    "uç hatası değeri": ilk(logp=[-1e9 * 7] * n0),
    "few-shot istem": klasor(ornekli, "harf"),
    "başka şık sırası": klasor(ters, "harf"),
    "boş alan": klasor(tam, "harf", surum=""),
    "boşluktan alan": klasor(tam, "harf", surum="  "),
    "metin olmayan alan": klasor(tam, "harf", ad={"a": 1}),
    "boş künye": ham(gz, "cikti.jsonl.gz", "{}"),
    "liste künye": ham(gz, "cikti.jsonl.gz", "[1]"),
    "kırpılmış gz": ham(gz[:-200], "cikti.jsonl.gz"),
    "gz olmayan gz": ham(b"{}", "cikti.jsonl.gz"),
    "UTF-16": ham("{}".encode("utf-16")),
    "iç içe JSON": ham(b"[" * 200000),
}
assert gonderim.dogrula(ham(gz, "cikti.jsonl.gz"), b=200)[0]["dogruluk"] == 1.0
for ad, d in bozuk.items():
    r, h = gonderim.dogrula(d, b=200)
    assert r is None and h, ad
print("harf: kendi biçimi ve lm-eval biçimi kabul; %d bozuk gönderim reddedildi" % len(bozuk))


class Arka:
    """Üçüncü maddede kopan, sonra düzelen sahte uç."""
    kop = None

    def olasilik(self, istem, aday):
        if self.kop is not None:
            self.kop -= 1
            if self.kop < 0:
                return -1e9
        return -1.0 - len(aday) / 100


def durur(f, *a):
    try:
        f(*a)
    except (ValueError, RuntimeError):
        return True
    return False


d = tempfile.mkdtemp()
yol = os.path.join(d, "cikti.jsonl")
K = {"model": "a", "uc": None, "dtype": "float32", "surum": "x"}
gonderim.kosum_ac(d, K)
arka = Arka()
arka.kop = sum(len(m["secenek"]) for m in M[:3])
assert durur(gonderim.ham_topla, arka, M[:8], yol)          # ölçülemeyen madde yazılmaz, koşum durur
assert len(open(yol, encoding="utf8").readlines()) == 3
b = open(yol, "rb").read()
open(yol, "wb").write(b[:-30])                              # yarım kalan son satır yeniden ölçülür
gonderim.kosum_ac(d, K)
gonderim.ham_topla(Arka(), M[:8], yol)
assert [json.loads(x)["kimlik"] for x in open(yol, encoding="utf8")] == [m["kimlik"] for m in M[:8]]
assert durur(gonderim.kosum_ac, d, dict(K, model="b")) and durur(gonderim.kosum_ac, d, dict(K, dtype="bfloat16"))
open(yol, "ab").write(b"bozuk\n{}\n")
assert durur(gonderim.ham_topla, Arka(), M[:8], yol)
print("koşum: kesilen ölçüm sürüyor, başka model ya da veri tipi karışmıyor")

t0 = time.time()
sohbet.oku("cevap" + " " * 100000 + "x", 4)
assert time.time() - t0 < 1 and sohbet.oku("Doğru cevap" + "\n " * 5000 + ": **B**", 4) == 1
print("okuyucu: uzun boşluk dizisi süreyi büyütmüyor")

# açıklamadan sonra son satırda tek başına duran harf cevaptır; önceki kurallar önceliklidir
_i = "Son ünlü ince.\n\nA) evda: uyum bozuk.\nB) evde: doğru.\nC) evte: benzeşme yanlış.\n\n"
for son, bek in (("**B**", 1), ("B", 1), ("(B)", 1), ("B.", 1), ("**C**", 2), ("**E**", None), ("b", None), ("Bitti", None)):
    assert sohbet.oku(_i + son, 4) == bek, (son, sohbet.oku(_i + son, 4))
assert sohbet.oku("Doğru cevap: A\n\nC", 4) == 0
print("okuyucu: son satırdaki tek harf okunuyor")
