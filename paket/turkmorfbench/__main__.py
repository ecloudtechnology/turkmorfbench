# -*- coding: utf-8 -*-
"""turkmorfbench — komut satırı.

    turkmorfbench olc --model ecloudtech/Erk-32B
    turkmorfbench olc --uc http://localhost:8000/v1 --model erk --katman tam
    turkmorfbench gonder --model kurum/model --klasor gonderim/
    turkmorfbench dogrula gonderim/
    turkmorfbench bilgi
"""
import argparse
import json
import sys

from . import __version__
from . import veri, olcum, rapor, oku, gonderim


def _ilerleme(i, n):
    print("  %d/%d" % (i, n), file=sys.stderr, flush=True)


def komut_olc(a):
    maddeler = veri.yukle(a.katman)
    maddeler = veri.suz(maddeler, kova=a.kova, gorev=a.gorev,
                        gercek=None if a.govde == "hepsi" else (a.govde == "gercek"),
                        en_fazla=a.en_fazla)
    print("madde: %d  (katman: %s)" % (len(maddeler), a.katman), file=sys.stderr)
    if not maddeler:
        sys.exit("süzgeçten madde geçmedi")

    if a.uc:
        arka = olcum.Uzak(a.uc, a.model, a.anahtar)
        if not arka.echo_destegi():
            sys.exit("Bu uç `echo` desteklemiyor; zorunlu seçim ölçülemez.\n"
                     "Sessizce üretim kipine düşmüyoruz: iki farklı şey aynı\n"
                     "sayı diye raporlanamaz. --kip uretim ile üretim ölçülebilir.")
        jetonla = None
    else:
        arka = olcum.Yerel(a.model, a.dtype)
        jetonla = arka.jetonla

    secim = uretim = None
    if a.kip in ("secim", "ikisi"):
        secim = olcum.secim_olc(arka, maddeler, _ilerleme, a.isci)
    if a.kip in ("uretim", "ikisi"):
        uretim = olcum.uretim_olc(arka, maddeler, oku, _ilerleme, a.isci)

    if secim is None:
        secim = {m["kimlik"]: (d, None) for m, (o, d) in
                 zip(maddeler, uretim.values())}
    r = rapor.kesitler(maddeler, secim, uretim, jetonla if not a.tokenizer_kapat else None)
    rapor.yazdir(r, a.ad or a.model)

    if a.cikti:
        json.dump({"model": a.model, "katman": a.katman, "kip": a.kip, "rapor": r},
                  open(a.cikti, "w"), ensure_ascii=False, indent=2)
        print("\nyazıldı: %s" % a.cikti, file=sys.stderr)


def komut_bilgi(a):
    m = veri.yukle("cekirdek")
    import collections
    k = collections.Counter(x["kova"] for x in m)
    g = collections.Counter(x["gercek"] for x in m)
    print("TurkMorfBench %s — eCloud Tech." % __version__)
    print("\nçekirdek katman: %d madde  (gerçek %d · uydurma %d)"
          % (len(m), g[True], g[False]))
    from .veri import TAM_N
    print("tam katman:      %s madde (ilk kullanımda indirilir)" % format(TAM_N, ",d").replace(",", "."))
    print("\nkovalar:")
    for a_, n in k.most_common():
        print("  %-28s %6d" % (a_, n))


def komut_gonder(a):
    import os
    os.makedirs(a.klasor, exist_ok=True)
    try:
        gonderim.kosum_ac(a.klasor, {"model": a.model, "uc": a.uc, "dtype": None if a.uc else a.dtype,
                                     "surum": __version__})
    except ValueError as e:
        sys.exit(str(e))
    if a.uc:
        arka = olcum.Uzak(a.uc, a.model, a.anahtar)
        if not arka.echo_destegi():
            sys.exit("Bu uç `echo` desteklemiyor; harf protokolü ölçülemez. "
                     "Sohbet protokolüyle gönderim için GONDERIM.md'ye bakın.")
        ayar = "uzak uç /v1/completions, echo"
    else:
        arka = olcum.Yerel(a.model, a.dtype)
        ayar = "yerel ağırlık, %s" % a.dtype
    try:
        gonderim.ham_topla(arka, veri.yukle("cekirdek"),
                           os.path.join(a.klasor, "cikti.jsonl"), _ilerleme)
    except (RuntimeError, ValueError) as e:
        sys.exit("Ölçüm durdu: %s" % e)
    yol = os.path.join(a.klasor, "model.json")
    if not os.path.exists(yol):
        k = dict.fromkeys(gonderim.ZORUNLU, "")
        k.update(ad=a.model.split("/")[-1], protokol="harf",
                 arac="turkmorfbench %s" % __version__, ayar=ayar)
        with open(yol, "w", encoding="utf8") as f:
            json.dump(k, f, ensure_ascii=False, indent=2)
    print("yazıldı: %s\nmodel.json içindeki boş alanları doldurup `turkmorfbench dogrula %s` koşun."
          % (a.klasor, a.klasor), file=sys.stderr)


def komut_dogrula(a):
    r, hata = gonderim.dogrula(a.klasor)
    if hata:
        print("GEÇERSİZ (%d sorun)" % len(hata))
        for h in hata[:20]:
            print("  -", h)
        return 1
    print("GEÇERLİ  %s · %s\n  doğruluk %%%.1f [%.1f–%.1f] · %d madde / %d küme\n"
          "  gerçek gövde %%%.1f · uydurma gövde %%%.1f · okunamayan %d"
          % (r["ad"], r["protokol"], 100 * r["dogruluk"], 100 * r["ga95"][0], 100 * r["ga95"][1],
             r["n"], r["n_kume"], 100 * r["gercek_govde"], 100 * r["uydurma_govde"], r["okunamadi"]))
    if r["atlanan_eski_madde"]:
        print("  3.6 çekirdeğinden kalan %d madde atlandı" % r["atlanan_eski_madde"])
    if a.cikti:
        with open(a.cikti, "w", encoding="utf8") as f:
            json.dump(r, f, ensure_ascii=False, indent=2)
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="turkmorfbench",
                                description="Türkçe morfoloji kıyası — eCloud Tech.")
    p.add_argument("--surum", action="version", version=__version__)
    alt = p.add_subparsers(dest="komut", required=True)

    o = alt.add_parser("olc", help="bir modeli ölç")
    o.add_argument("--model", required=True, help="HF yolu ya da uç nokta model adı")
    o.add_argument("--uc", help="OpenAI uyumlu uç (verilmezse yerel ağırlık)")
    o.add_argument("--anahtar", help="uç için API anahtarı")
    o.add_argument("--katman", default="cekirdek", choices=["cekirdek", "tam"])
    o.add_argument("--kip", default="ikisi", choices=["secim", "uretim", "ikisi"])
    o.add_argument("--kova", nargs="*", help="yalnız bu kovalar")
    o.add_argument("--gorev", nargs="*", help="yalnız bu görevler")
    o.add_argument("--govde", default="hepsi", choices=["hepsi", "gercek", "uydurma"])
    o.add_argument("--en-fazla", type=int, dest="en_fazla")
    o.add_argument("--dtype", default="bfloat16")
    o.add_argument("--ad", help="raporda görünecek ad")
    o.add_argument("--cikti", help="JSON rapor dosyası")
    o.add_argument("--tokenizer-kapat", action="store_true", dest="tokenizer_kapat")
    o.add_argument("--isci", type=int, help="uzak uçta paralel istek sayısı (varsayılan 8)")
    o.set_defaults(fn=komut_olc)

    g = alt.add_parser("gonder", help="liderlik tablosu için ham çıktı üret (harf)")
    g.add_argument("--model", required=True)
    g.add_argument("--klasor", required=True)
    g.add_argument("--uc")
    g.add_argument("--anahtar")
    g.add_argument("--dtype", default="float32", help="büyük modeller için bfloat16")
    g.set_defaults(fn=komut_gonder)

    d = alt.add_parser("dogrula", help="gönderim klasörünü denetle ve puanla")
    d.add_argument("klasor")
    d.add_argument("--cikti", help="JSON sonuç dosyası")
    d.set_defaults(fn=komut_dogrula)

    b = alt.add_parser("bilgi", help="kıyas hakkında")
    b.set_defaults(fn=komut_bilgi)

    a = p.parse_args(argv)
    try:
        return a.fn(a) or 0
    except olcum.EksikPaket as e:
        print(e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
