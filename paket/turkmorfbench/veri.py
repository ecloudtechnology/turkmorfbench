# -*- coding: utf-8 -*-
"""Madde kümesini yükler. Çekirdek pakette gömülü; tam küme istenirse indirilir."""
import json
import os

KOK = os.path.dirname(os.path.abspath(__file__))
CEKIRDEK = os.path.join(KOK, "veri", "cekirdek.json")
TAM_N = 466_517          # tek doğru kaynak: kova_sayilari.json (tutarlilik.py denetler)
CEKIRDEK_N = 1_836
# Tam küme, sabitlenmiş veri kümesi sürümünden indirilir ve özetiyle doğrulanır.
TAM_ADRES = ("https://huggingface.co/datasets/ecloudtech/TurkMorfBench/resolve/"
             "a6f9b466e312b400e337c1367ed64811a4972bc1/turkmorfbench_v3_tam.jsonl")
TAM_SHA256 = "19c4f05909a3706a29fd0e9b201e8c2b3211787592694c76635ce5a0de12300a"


def _tam_indir(hedef):
    """Tam kümeyi geçici dosyaya indirir; özeti tutmazsa hedefe yazmaz."""
    import hashlib
    import urllib.request
    os.makedirs(os.path.dirname(os.path.abspath(hedef)), exist_ok=True)
    gecici = "%s.%d.indiriliyor" % (hedef, os.getpid())
    ozet = hashlib.sha256()
    try:
        with urllib.request.urlopen(TAM_ADRES) as g, open(gecici, "wb") as c:
            for parca in iter(lambda: g.read(1 << 20), b""):
                ozet.update(parca)
                c.write(parca)
        if ozet.hexdigest() != TAM_SHA256:
            raise RuntimeError("Tam küme doğrulanamadı: indirilen dosyanın SHA-256 özeti "
                               "beklenenden farklı. İndirmeyi yeniden deneyin.")
        os.replace(gecici, hedef)
    finally:
        if os.path.exists(gecici):
            os.remove(gecici)


def yukle(katman="cekirdek", onbellek=None):
    """`cekirdek` (pakette gömülü, CEKIRDEK_N madde) ya da `tam` (TAM_N madde, indirilir).

    Tam küme 158 MB; pakete konmaz, ilk kullanımda indirilip önbelleğe alınır.
    """
    if katman == "cekirdek":
        with open(CEKIRDEK, encoding="utf8") as f:
            return json.load(f)["maddeler"]

    # Önbellek dosyası SÜRÜM TAŞIR. Sürümsüz adla, veri düzeltildikten sonra
    # bir kez indirmiş kullanıcı sonsuza kadar eski altınla ölçerdi.
    from . import __version__
    onbellek = onbellek or os.path.join(
        os.path.expanduser("~"), ".cache", "turkmorfbench",
        "tam-%s.jsonl" % __version__)
    if not os.path.exists(onbellek):
        print("tam küme indiriliyor (~158 MB, bir kez)…")
        _tam_indir(onbellek)
    with open(onbellek, encoding="utf8") as f:
        maddeler = [json.loads(s) for s in f if s.strip()]
    if len(maddeler) != TAM_N:
        raise RuntimeError("Tam kümede %d madde var, %d bekleniyordu: %s"
                           % (len(maddeler), TAM_N, onbellek))
    return maddeler


def suz(maddeler, kova=None, gercek=None, gorev=None, en_fazla=None, tohum=1337):
    """Madde süzme. `gercek=False` yalnız uydurma gövdeler demektir."""
    c = maddeler
    if kova:
        k = {kova} if isinstance(kova, str) else set(kova)
        c = [m for m in c if m["kova"] in k]
    if gercek is not None:
        c = [m for m in c if m["gercek"] is gercek]
    if gorev:
        g = {gorev} if isinstance(gorev, str) else set(gorev)
        c = [m for m in c if m["gorev"] in g]
    if en_fazla and len(c) > en_fazla:
        import random
        random.Random(tohum).shuffle(c)
        c = c[:en_fazla]
    return c
