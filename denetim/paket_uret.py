# -*- coding: utf-8 -*-
"""Kör altın cevap denetimi için denetçi dosyasını üretir (Excel).

Kullanım: python denetim/paket_uret.py <çıktı.xlsx>      (openpyxl gerekir)

Örneklem çekirdek katmandan alınır: her kovadan 20 madde; iki gövde türünü birlikte
içeren kovalarda 20 gerçek + 20 uydurma; 20'den az maddesi olan kovada hepsi.
Dosyada altın cevap, çeldirici adları ve model sonuçları bulunmaz. Şık sırası bu
denetime özgü tohumla yeniden karıştırılır. Bütün denetçiler aynı dosyayı alır.
"""
import collections
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "paket"))
from turkmorfbench import veri

TOHUM = 20270115
N = 20
EK = {
    "belirtme": "belirtme hâli (-i)", "yonelme": "yönelme hâli (-e)", "bulunma": "bulunma hâli (-de)",
    "ayrilma": "ayrılma hâli (-den)", "tamlayan": "tamlayan eki (-in)", "vasita": "vasıta eki (-le)",
    "edilgen": "edilgen çatı", "ettirgen": "ettirgen çatı", "genis": "geniş zaman, 1. tekil kişi",
    "olumsuz_genis": "geniş zamanın olumsuzu, 1. tekil kişi", "siz": "yapım eki -siz", "sal": "yapım eki -sel",
    "les": "yapım eki -leş", "le": "yapım eki -le", "li": "yapım eki -li", "ci": "yapım eki -ci",
    "lik": "yapım eki -lik",
}
KISI = {"1t": "1. tekil iyelik", "2t": "2. tekil iyelik", "3t": "3. tekil iyelik",
        "1c": "1. çoğul iyelik", "2c": "2. çoğul iyelik", "3c": "3. çoğul iyelik"}


def ek_adi(g):
    if g in EK:
        return EK[g]
    if g.startswith("derinlik_"):
        return "ek zinciri"
    sayi, kisi, hal = g.split("-")
    return "%s + %s + %s" % ({"tek": "tekil", "cog": "çoğul"}[sayi], KISI[kisi], EK[hal])


def ornekle():
    """[(sıra no, madde, karıştırılmış şıklar)] — puanla.py aynı işlevi kullanır."""
    rng = random.Random(TOHUM)
    grup = collections.defaultdict(list)
    for m in veri.yukle("cekirdek"):
        grup[(m["kova"], m["gercek"])].append(m)
    sec = []
    for k in sorted(grup):
        g = sorted(grup[k], key=lambda m: m["kimlik"])
        sec += rng.sample(g, min(N, len(g)))
    rng.shuffle(sec)
    cik = []
    for i, m in enumerate(sec, 1):
        s = list(m["secenek"])
        rng.shuffle(s)
        cik.append((i, m, s))
    return cik


def yaz(yol):
    from openpyxl import Workbook
    from turkmorfbench import __version__
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    w = Workbook()
    a = w.active
    a.title = "Yönerge"
    ornek = ornekle()
    for s in [
        "TurkMorfBench kör altın cevap denetimi",
        "",
        "Her satırda bir gövde, istenen ek ve aday biçimler var. Yazım ve ses kurallarına göre doğru olan adayı seçin.",
        "",
        "1. “Karar” sütununda A, B, C, D ya da E seçin.",
        "2. Birden çok aday doğruysa “birden çok”, hiçbiri doğru değilse “hiçbiri”, karar veremiyorsanız “emin değilim” seçin.",
        "3. Bu üç durumda ya da itirazınız varsa “Not” sütununa kısa gerekçe yazın.",
        "4. “Uydurma” gövdeler gerçek kelime değildir; gerçek bir Türkçe kelime gibi ses kurallarına göre çekimleyin.",
        "5. Sözlük ve yazım kılavuzu kullanabilirsiniz. Yayımlanan veri setine ve model sonuçlarına bakmayın,",
        "    diğer denetçilerle maddeleri konuşmayın.",
        "",
        "Toplam %d madde. Ara verip sonra sürdürebilirsiniz. Dosya sürümü: TurkMorfBench %s." % (len(ornek), __version__),
        "",
        "Ad soyad:", "Uzmanlık alanı:", "Tarih:",
        "Raporda adınız geçsin mi (evet / hayır):",
    ]:
        a.append([s])
    a.column_dimensions["A"].width = 120
    a["A1"].font = Font(bold=True, size=15)
    for r in a["A1:A17"]:
        r[0].alignment = Alignment(wrap_text=True, vertical="top")

    d = w.create_sheet("Denetim")
    d.append(["No", "Gövde", "Tür", "Okunuş", "İstenen ek", "A", "B", "C", "D", "E", "Karar", "Not"])
    for i, m, s in ornek:
        d.append([i, m["govde"], "gerçek" if m["gercek"] else "uydurma", m.get("okunus") or "",
                  ek_adi(m["gorev"])] + s + [""] * (5 - len(s)) + ["", ""])
    for c in d[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F2933")
    for h, g in zip("ABCDEFGHIJKL", (6, 20, 10, 24, 34, 24, 24, 24, 24, 24, 15, 44)):
        d.column_dimensions[h].width = g
    son = len(ornek) + 1
    for r in d["B2:J%d" % son]:
        for c in r:
            c.number_format = "@"
    for r in d["K2:L%d" % son]:
        for c in r:
            c.fill = PatternFill("solid", fgColor="FFF8E1")
    dv = DataValidation(type="list", formula1='"A,B,C,D,E,birden çok,hiçbiri,emin değilim"', allow_blank=True)
    d.add_data_validation(dv)
    dv.add("K2:K%d" % son)
    d.freeze_panes = "C2"
    w.save(yol)
    return len(ornek)


if __name__ == "__main__":
    print("%d madde yazıldı: %s" % (yaz(sys.argv[1]), sys.argv[1]))
