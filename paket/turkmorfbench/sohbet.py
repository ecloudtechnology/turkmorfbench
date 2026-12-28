# -*- coding: utf-8 -*-
"""Sohbet protokolü: istem ve cevap okuyucu.

Sohbet şablonuyla sorulan modelden yalnız harf istenir. Okuyucu, cevabı şıkları
inceleyerek yazan modellerde ilk geçen harfi değil bildirilen sonucu alır;
açık bir sonuç yoksa cevap okunamadı (None) sayılır ve yanlış puanlanır.
"""
import re

HARF = "ABCDEFGH"
_TR = "A-Za-zÇĞİÖŞÜçğıöşüâîû"

ISTEM = (
    "Aşağıda bir Türkçe gövde ve bu gövdeden türetilmiş aday biçimler var. Adaylardan yalnız biri Türkçenin "
    "ses ve ek kurallarına (ünlü uyumu, ünsüz benzeşmesi, yumuşama, kaynaştırma, ek sırası) uygundur; "
    "diğerleri bu kurallardan en az birini çiğner. Gövde gerçek bir kelime olmayabilir; o durumda da "
    "kurallara göre karar ver.\n\n"
    "Gövde: {govde}\n\n"
    "{secenekler}\n\n"
    "Yalnız doğru adayın harfini yaz."
)

_ACIK = re.compile(
    r"(?:doğru\s+(?:cevap|yanıt|aday|seçenek|şık|biçim)|cevap|yanıt)\s*(?:şudur|budur|olan|ise)?"
    r"\s*[:：]?\s*(?:\*\*)?\s*\(?([A-H])(?![%s])" % _TR, re.I)
_SIRA_SONU = re.compile(r"assistant|\nuser\n|\nmodel\n|<\|im_end\|>|<end_of_turn>")


def istem_kur(m):
    """Maddenin sohbet istemi; şık sırası `secenek` alanındaki sıradır."""
    return ISTEM.format(govde=m["govde"], secenekler="\n".join(
        "%s) %s" % (HARF[i], b) for i, b in enumerate(m["secenek"])))


def oku(cevap, n):
    """Cevaptan seçilen şıkkın sırası (0..n-1) ya da None."""
    g = HARF[:n]
    t = cevap or ""
    m = _SIRA_SONU.search(t)
    if m:                                   # şablon sızıntısı: modelin sırası orada biter
        t = t[:m.start()]
    t = t.strip()
    yalin = t.strip("*").strip()
    if len(yalin) == 1 and yalin.upper() in g:
        return g.index(yalin.upper())
    satir = [x.strip().lstrip("-•* ").strip() for x in t.splitlines() if x.strip()]
    # şıkları tek tek inceleyen cevap: birden çok satır farklı şık harfiyle başlar
    liste = len({x[0] for x in satir if len(x) > 1 and x[0] in g and x[1] in ").:"}) >= 2
    ilk = yalin.splitlines()[0] if yalin else ""
    if (yalin and yalin[0] in g and (len(yalin) == 1 or not yalin[1].isalpha())
            and (not liste or ":" not in ilk)):
        return g.index(yalin[0])
    acik = [x.group(1) for x in _ACIK.finditer(re.sub(r"\s+", " ", t)) if x.group(1) in g]
    if acik:
        return g.index(acik[-1])
    kalin = set(re.findall(r"\*\*\s*\(?([%s])[\)\.\*]" % g, t))
    if len(kalin) == 1 and not liste:
        return g.index(kalin.pop())
    if satir:
        son = set(re.findall(r"(?<![%s])([%s])\)" % (_TR, g), satir[-1]))
        if len(son) == 1:
            return g.index(son.pop())
        tek = satir[-1].strip("*_()[].: ")    # açıklamadan sonra tek başına yazılan harf: "**D**"
        if len(tek) == 1 and tek in g:
            return g.index(tek)
    return None
