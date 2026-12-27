# -*- coding: utf-8 -*-
"""Liderlik tablosuna gönderim: ham çıktı üretimi ve doğrulama.

Bir gönderim iki dosyalı bir klasördür:

    model.json          modelin kimliği, protokol ve koşum ayarları
    cikti.jsonl[.gz]    çekirdeğin 1.778 maddesinin tamamı, madde başına bir satır
        harf    {"kimlik": "...", "logp": [şık başına toplam log-olasılık, `secenek` sırasıyla]}
        sohbet  {"kimlik": "...", "cevap": "modelin değiştirilmemiş cevabı"}

3.6 çekirdeğiyle (1.836 madde) alınmış çıktılar da kabul edilir: bugünkü çekirdekte olmayan
58 madde puanlanmadan geçilir, kalan maddelerin şıkları ve sırası aynıdır.

lm-evaluation-harness'ın `--log_samples` dosyası `harf` için doğrudan kabul edilir.

Doğruluk ve güven aralığı gönderenden alınmaz; ham çıktıdan burada hesaplanır.
Böylece tablodaki her satır aynı kodla, aynı yöntemle puanlanmış olur.
"""
import gzip
import json
import math
import os
import zlib

from . import olcum, sohbet, veri
from .istatistik import kume_bootstrap

ZORUNLU = ("ad", "gelistirici", "kaynak", "surum", "protokol", "arac", "ayar",
           "egitim_beyani", "gonderen")
PROTOKOL = ("harf", "sohbet")
OLCULEMEDI = -1e6      # karakter başına bu değerin altı ölçüm değil, uç hatasıdır
ACIKLAMA = {
    "ad": "tabloda görünecek model adı",
    "gelistirici": "modeli geliştiren kişi ya da kurum",
    "kaynak": "ağırlıkların ya da API'nin herkese açık adresi",
    "surum": "ağırlık commit'i ya da API sürüm adı ve koşum tarihi",
    "protokol": "harf (log-olasılık) ya da sohbet",
    "arac": "ölçüm aracı ve sürümü",
    "ayar": "veri tipi, BOS, sohbet şablonu, çözümleme ayarları",
    "egitim_beyani": "TurkMorfBench maddeleri, kural motoru ya da teşhis çıktısı eğitimde kullanıldı mı",
    "gonderen": "gönderen kişi ya da kurum",
}


def _ac(yol, kip="rt"):
    return gzip.open(yol, kip, encoding="utf8") if yol.endswith(".gz") else open(yol, kip, encoding="utf8")


def kosum_ac(klasor, kosum):
    """Koşumun kimliğini ölçümden ÖNCE yazar; başka modelin ya da ayarın çıktısına ekleme yapılmaz."""
    yol, cikti = os.path.join(klasor, "kosum.json"), os.path.join(klasor, "cikti.jsonl")
    if os.path.exists(yol):
        with open(yol, encoding="utf8") as f:
            eski = json.load(f)
        if eski != kosum:
            fark = ["%s: %r -> %r" % (k, eski.get(k), kosum.get(k))
                    for k in sorted(set(eski) | set(kosum)) if eski.get(k) != kosum.get(k)]
            raise ValueError("klasörde başka bir koşum var (%s); yeni bir klasör seçin" % "; ".join(fark))
    elif os.path.exists(cikti) and os.path.getsize(cikti):
        raise ValueError("klasörde hangi koşuma ait olduğu bilinmeyen bir cikti.jsonl var; yeni bir klasör seçin")
    else:
        with open(yol, "w", encoding="utf8") as f:
            json.dump(kosum, f, ensure_ascii=False, indent=2)


def _surdur(yol):
    """Yazılmış kimlikler. Yarım kalan son satır dosyadan kırpılır; ortadaki bozuk satır hatadır."""
    var = set()
    if not os.path.exists(yol):
        return var
    with open(yol, "rb+") as f:
        veri_ = f.read()
        saglam = veri_.rfind(b"\n") + 1
        for no, s in enumerate(veri_[:saglam].split(b"\n"), 1):
            if s.strip():
                try:
                    var.add(json.loads(s.decode("utf8"))["kimlik"])
                except (ValueError, KeyError, TypeError) as e:
                    raise ValueError("%s, satır %d bozuk: %s" % (yol, no, e))
        f.truncate(saglam)
    return var


def ham_topla(arka, maddeler, yol, ilerleme=None):
    """`harf` gönderimi için şık başına TOPLAM log-olasılıkları yazar; yarım kalan koşum sürer."""
    var = _surdur(yol)
    with open(yol, "a", encoding="utf8") as f:
        for i, m in enumerate(maddeler):
            if m["kimlik"] in var:
                continue
            onek = olcum.ISTEM % (m["govde"], "")
            puan = [arka.olasilik(onek, c) for c in m["secenek"]]
            if not all(math.isfinite(x) and x > OLCULEMEDI for x in puan):
                raise RuntimeError("%s için log-olasılık alınamadı; aynı komut kaldığı yerden sürdürür"
                                   % m["kimlik"])
            lp = [x * max(1, len(c)) for x, c in zip(puan, m["secenek"])]
            f.write(json.dumps({"kimlik": m["kimlik"], "secenek": m["secenek"], "logp": lp},
                               ensure_ascii=False) + "\n")
            f.flush()
            if ilerleme and (i + 1) % 100 == 0:
                ilerleme(i + 1, len(maddeler))


def _satir(r):
    """Kendi biçimimiz ya da lm-eval örneği -> (kimlik, logp | None, cevap | None, secenek | None)."""
    if "doc" in r and "filtered_resps" in r:
        d, a = r["doc"], r.get("arguments")
        a = [a["gen_args_%d" % i] for i in range(len(a))] if isinstance(a, dict) else []
        istem = (olcum.ISTEM % (d["govde"], "")).rstrip()
        if [(x["arg_0"], x["arg_1"]) for x in a] != [(istem, " " + c) for c in d["secenek"]]:
            raise ValueError("istem protokoldekinden farklı (few-shot, sohbet şablonu ya da değiştirilmiş görev)")
        return d.get("kimlik"), [float(x[0]) for x in r["filtered_resps"]], None, d["secenek"]
    return r.get("kimlik"), r.get("logp"), r.get("cevap"), r.get("secenek")


def _satirlar(yol):
    """(satır no, metin) üretir; okunamayan dosyada ValueError verir."""
    try:
        with _ac(yol) as f:
            for no, s in enumerate(f, 1):
                if s.strip():
                    yield no, s
    except (OSError, EOFError, UnicodeDecodeError, zlib.error) as e:
        raise ValueError("çıktı dosyası okunamadı: %s" % e)


def _logp_gecerli(logp, secenek):
    """Şık başına bir sayı; sonlu, pozitif olmayan ve ölçülmüş bir log-olasılık."""
    if not isinstance(logp, list) or len(logp) != len(secenek):
        return False
    try:
        return all(isinstance(x, (int, float)) and not isinstance(x, bool)
                   and OLCULEMEDI * max(1, len(c)) < float(x) <= 1e-3 for x, c in zip(logp, secenek))
    except OverflowError:
        return False


def cikti_bul(klasor):
    for ad in ("cikti.jsonl", "cikti.jsonl.gz"):
        if os.path.exists(os.path.join(klasor, ad)):
            return os.path.join(klasor, ad)
    return None


def dogrula(klasor, b=5000):
    """(sonuç | None, hatalar). Hata varsa sonuç üretilmez."""
    hata = []
    try:
        with open(os.path.join(klasor, "model.json"), encoding="utf8") as f:
            kunye = json.load(f)
    except (OSError, ValueError, RecursionError) as e:
        return None, ["model.json okunamadı: %s" % e]
    if not isinstance(kunye, dict):
        return None, ["model.json bir nesne olmalı"]
    for k in ZORUNLU:
        if not isinstance(kunye.get(k), str) or not kunye[k].strip():
            hata.append("model.json: `%s` dolu bir metin olmalı (%s)" % (k, ACIKLAMA[k]))
    protokol = kunye.get("protokol")
    if protokol not in PROTOKOL:
        hata.append("model.json: `protokol` harf ya da sohbet olmalı")
    yol = cikti_bul(klasor)
    if not yol:
        hata.append("cikti.jsonl ya da cikti.jsonl.gz yok")
    if hata:
        return None, hata

    maddeler = veri.yukle("cekirdek")
    idx = {m["kimlik"]: m for m in maddeler}
    eski = veri.cikarilan()
    atlanan = set()
    secilen = {}
    try:
        for no, s in _satirlar(yol):
            try:
                kimlik, logp, cevap, secenek = _satir(json.loads(s))
            except (ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError) as e:
                hata.append("satır %d okunamadı: %s" % (no, e))
                continue
            if isinstance(kimlik, str) and kimlik in eski:
                atlanan.add(kimlik)
                continue
            m = idx.get(kimlik) if isinstance(kimlik, str) else None
            if m is None:
                hata.append("satır %d: çekirdekte olmayan kimlik %.60r" % (no, kimlik))
            elif kimlik in secilen:
                hata.append("satır %d: %s ikinci kez geçiyor" % (no, kimlik))
            elif secenek is not None and secenek != m["secenek"]:
                hata.append("satır %d: %s şıkları ya da sırası bu sürümdekinden farklı" % (no, kimlik))
            elif protokol == "harf":
                n = len(m["secenek"])
                if not _logp_gecerli(logp, m["secenek"]):
                    hata.append("satır %d: %s için %d ölçülmüş log-olasılık (sonlu, en çok 0) beklenir"
                                % (no, kimlik, n))
                    continue
                # Eşit puanda `secenek` sırasında önce gelen şık seçilir (lm-eval göreviyle aynı kural).
                puan = [x / max(1, len(c)) for x, c in zip(logp, m["secenek"])]
                secilen[kimlik] = max(range(n), key=puan.__getitem__)
            else:
                if not isinstance(cevap, str):
                    hata.append("satır %d: `cevap` metin olmalı" % no)
                    continue
                secilen[kimlik] = sohbet.oku(cevap, len(m["secenek"]))
    except ValueError as e:
        hata.append(str(e))
    eksik = [k for k in idx if k not in secilen]
    if eksik and not hata:
        hata.append("%d madde eksik (ilk: %s)" % (len(eksik), eksik[0]))
    if hata:
        return None, hata

    dogru = [int(secilen[m["kimlik"]] == m["altin_sira"]) for m in maddeler]
    ga = kume_bootstrap(maddeler, dogru, "hucre", b=b)
    kova = {}
    for m, d in zip(maddeler, dogru):
        kova.setdefault(m["kova"], {}).setdefault(m["gercek"], []).append(d)
    # Uydurma gövde yalnız bazı kovalarda var; kıyas iki türü birlikte içeren kovalarda yapılır.
    karma = [v for v in kova.values() if len(v) == 2]
    ger = [x for v in karma for x in v[True]]
    uyd = [x for v in karma for x in v[False]]
    return {
        "ad": kunye["ad"], "gelistirici": kunye["gelistirici"], "protokol": protokol,
        "n": len(dogru), "dogruluk": ga.ortalama, "ga95": list(ga.ci), "n_kume": ga.n_kume,
        "gercek_govde": sum(ger) / len(ger), "uydurma_govde": sum(uyd) / len(uyd),
        "atlanan_eski_madde": len(atlanan),
        "okunamadi": sum(v is None for v in secilen.values()),
        "kova": {k: round(sum(sum(x) for x in v.values()) / sum(len(x) for x in v.values()), 4)
                 for k, v in sorted(kova.items())},
    }, []
