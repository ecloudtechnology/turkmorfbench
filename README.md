# TurkMorfBench

**Turkish morphology benchmark for language models** — 466,517 items, 14 buckets,
nonce-stem controls, per-bucket diagnosis, tokenizer analysis.
**Dil modelleri için Türkçe morfoloji kıyası** — 466.517 madde, 14 kova,
uydurma gövde kontrolü, kova bazında teşhis, tokenizer çözümlemesi.

[eCloud Tech.](https://www.e-cloud.web.tr) · code Apache-2.0 · data CC BY 4.0 ·
[data](https://huggingface.co/datasets/ecloudtech/TurkMorfBench) ·
[code](https://github.com/ecloudtechnology/turkmorfbench) · release **3.9.2** ·
DOI [10.5281/zenodo.25641463](https://doi.org/10.5281/zenodo.25641463)

```bash
pip install turkmorfbench               # API endpoint / API uç noktası
pip install "turkmorfbench[yerel]"      # local weights / yerel model

turkmorfbench olc --model ecloudtech/Erk-32B                          # local weights
turkmorfbench olc --uc http://localhost:8000/v1 --model my-model     # OpenAI-compatible endpoint
turkmorfbench bilgi
```

A run does not return a score; it returns a diagnosis — which rule fails, on which
stem-final sound, on real versus nonce stems, and whether the tokenizer kept the
stem intact:

```
ZORUNLU SEÇİM   161 / 260   %61.9
GÖVDE TÜRÜ      gerçek 124/179 %69.3 · uydurma 37/81 %45.7
KOVA            istisna_uyum_kirici 0/12 · ek_zinciri 4/15 · cati 5/11 · ad_cekimi 33/48 · fiil_cekimi 10/10
SON SES         t 6/18 %33.3 · ç 4/10 %40.0 · p 6/12 %50.0 · ünlü 28/37 %75.7
HANGİ KURAL     uyum 28 · iyelik_unlu 22 · zamir_n 10
```

---

## Türkçe

### Ne ölçüyor

Türkçede ek seçimi katı kurallara bağlıdır: büyük ve küçük ünlü uyumu, ünsüz
benzeşmesi, yumuşama, kaynaştırma. Üstüne sözlüksel istisnalar (`burun → burnu`,
`kalp → kalbi`, `ret → reddi`) ve okunuşa bağlı ekler (`TCDD'yi`, `2026'da`) biner.
TurkMorfBench her birini ayrı ayrı ölçer ve **hangisinde düştüğünü söyler.**

| Kova | Anahtar | Madde | Ne sınıyor |
|---|---|---|---|
| ad paradigma yuvaları | `ad_yuva` | 283.360 | çokluk + iyelik + hâl yığını, zamir n'si |
| ad çekimi | `ad_cekimi` | 166.424 | 7 hâl, ünlü uyumu, benzeşme, yumuşama, kaynaştırma |
| ek zinciri | `ek_zinciri` | 9.544 | 1'den 8'e derinlik, ek sırası |
| fiil çekimi | `fiil_cekimi` | 1.792 | 7 zaman/kip, olumsuzluk, geniş zaman istisnaları |
| yapım eki | `yapim_eki` | 1.477 | -lIk, -CI, -lI, -sIz, -sAl, -lAş, -lA |
| özel ad | `istisna_ozel_ad` | 1.200 | kesme işareti, yumuşamama (Sinop'a) |
| birleşik isim | `istisna_birlesik_isim` | 896 | buzdolabına |
| çatı | `cati` | 728 | edilgen, dönüşlü, işteş, ettirgen |
| sayı | `istisna_sayi` | 507 | okunuşa göre ek (2026'da) |
| kısaltma | `istisna_kisaltma` | 304 | okunuşa göre ek (TCDD'yi) |
| ünlü düşmesi | `istisna_unlu_dusmesi` | 177 | burnu, aklı, nakdi · TDK doğrulamalı |
| uyum kırıcı alıntı | `istisna_uyum_kirici` | 71 | kalbi, rolü, kıraati · TDK doğrulamalı |
| ünsüz ikizleşmesi | `istisna_ikizlesme` | 35 | reddi, tıbbı, zıddı · TDK doğrulamalı |
| kaynaştırma istisnası | `istisna_kaynastirma_istisna` | 2 | suyu, neyi |
| **toplam** | | **466.517** | 14 kova |

İki katman: `cekirdek` (1.836 madde, kova dengeli, dakikalar içinde koşar, teşhis
için) ve `tam` (466.517 madde, tasarlanan kapsamın tamamı). Çekirdek bilerek
kova dengelidir; tam kümenin yansız tahmini değildir, ikisi karşılaştırılmaz.

### Tasarım

**Uydurma (wug) gövdeler.** Gerçek kelimede doğru eki üretmek ezberle mümkündür;
*zakak*, *vısep* gibi gövdeler hiçbir külliyatta geçmez, doğru ek ancak kuralla
üretilir. Kıyas gerçek ve uydurma gövdeyi aynı ses ortamlarında yan yana koyar; Türkçede gerçek kelimesi bulunmayan ortamları uydurma gövdeler doldurur.

**Tasarlanmış kapsam.** Ek seçimini belirleyen eksenler önce çaprazlanır — son
ünlü (8) × son ses sınıfı (8) × hece sayısı (3) × iç uyum (2) = **320 hücre** —
gövdeler sonra bu hücreleri doldurmak için üretilir; düzeltme imli ünlüler (â, î, û)
120 hücre daha ekler. 320 hücrenin 39'unda Türkçede gerçek kelime yoktur; kıyas
oraları uydurma gövdelerle sınar.

**Altın veri.** Kural motorundan gelir, hiçbir aşamada bir dil modelinden gelmez.
Sözlüksel düzensizlik bayrakları [Zemberek](https://github.com/ahmetaa/zemberek-nlp)
sözlüğünden alınır (Apache-2.0); çözümleyicisi kullanılmaz. Motorun 270 elle
yazılmış altın iddiası vardır ve hepsi geçer. Üç istisna kovasının (ünlü düşmesi,
uyum kırıcı, ikizleşme) **283 maddesinin tamamının** altını [TDK Güncel Türkçe Sözlük](https://sozluk.gov.tr)
ile birebir doğrulanmıştır; TDK'nın biçim vermediği ya da birden fazla biçim
verdiği gövdeler (`hak` → *hakkı* / *hakki*) kıyasa alınmaz.

**Bağımsız dış sınav.** Motor, Universal Dependencies Türkçe ağaç bankalarına
(BOUN, IMST, Penn) karşı koşulur: üçünün aynı etiketlediği 25.681 (gövde, yuva)
çiftinde yüzey biçimini birebir **%91,5**, yazım normalleştirilince **%93,9**
oranında yeniden üretir. Aradaki fark UD'nin kesme işareti ve düzeltme imi
kullanımından gelir; iki sayı ayrı raporlanır.

### Protokol

**Zorunlu seçim** birincil kiptir: altın biçim ile aynı derinlikte kural ihlali
çeldiricileri arasından log-olasılıkla seçtirilir, çıktı ayrıştırılmaz. Şıklar
madde kimliğinden türetilen bir sırayla karıştırılmıştır (`altin_sira`). Serbest
üretim ikincil kiptir ve "okunamadı" ile "yanlış" ayrı sayılır.

**Puanlama.** Aday, `log P(aday | istem)` toplamının adayın **karakter sayısına**
bölünmesiyle puanlanır (`harf`). Karakter sayısı tokenizer'dan bağımsızdır; jeton
sayısına bölmek, kelimeyi kaç parçaya böldüğüne göre modelleri farklı cezalandırır.
Kural, uzunluk yanlılığına göre seçilmiştir: adayların uzunluğu farklı olan
çekirdek maddelerde altın %37,4 oranında en kısadır, `harf` 17 modelde %39,7–45,6
oranında en kısayı seçer; kalan yanlılık raporlanır, gizlenmez. Yerel ve uzak arka uç aynı jeton
sınırı kuralını uygular; uzak uç `/v1/completions` yanıtında `text_offset`
döndürmek zorundadır, yoksa ölçüm durur.

**Kurala duyarlılık.** `turkmorfbench.duyarlilik` modeli bir kez koşturur ve altı
kuralı aynı ham büyüklüklerden türetir: `ham`, `jeton`, `harf`, `pmi`, `pmi_harf`
ve beş kuralın Copeland uzlaşısı `esli`. İki sistem karşılaştırılırken farkın
yönünün kuraldan kurala değişip değişmediği raporlanır.

**Güven aralığı.** 466.517 madde 466.517 bağımsız gözlem değildir: bir gövde
onlarca madde doğurur, bir fonolojik hücre yüzlerce gövdeyi aynı kurala bağlar.
`turkmorfbench.istatistik` yeniden örnekleme birimini maddeden **kümeye** taşır
(gövde: 32.140 küme · fonolojik hücre: 440 hücre, hücresiz maddeler gövdeye göre; toplam 5.147 küme) ve her koşumda tasarım etkisini
ölçüp bildirir. İki model, ayrı aralıkların çakışmasına bakılarak değil, eşli
farkın kümeli önyüklemesiyle karşılaştırılır (`esli_fark`).

```python
from turkmorfbench.istatistik import kume_bootstrap, esli_fark, tasarim_etkisi
from turkmorfbench.duyarlilik import bilesen_topla, karsilastir, rapor
s = kume_bootstrap(maddeler, dogru, anahtar="hucre")
f = esli_fark(maddeler, a_dogru, b_dogru, anahtar="hucre")
print(rapor(karsilastir(bilesen_topla(arka_a, maddeler), bilesen_topla(arka_b, maddeler), maddeler, "A", "B"), "A", "B"))
```

### Bulgular

**Uydurma gövdede doğruluk 14–23 puan daha düşük.** 17 modelin tamamı uydurma gövdelerde
gerçek gövdelere göre geride kalır (`harf` kuralı; ortak üç kovada, kova içinde karşılaştırma:
500 gerçek, 498 uydurma madde). Modeller eki yalnız kuraldan kurmuyor, tanıdık kelimelerin
biçimlerinden de yararlanıyor. Türkçede gerçek kelimesi bulunmayan ses hücrelerinde
fark, son ses sınıfı eşitlendiğinde 13–27 puandır (120 uydurma madde).

**Liderlik tablosu.** 3.6 çekirdeği (1.836 madde), `harf` kuralı, hücre kümeli %95 güven aralığı (hücre etiketi olmayan maddeler gövdeye göre kümelenir), tek sabit betik, bf16, şık sırası
dondurulmuş. TurkishMMLU: aynı sabit betikle 652 temiz soru (beş şık, şans %20). Erk modelleri bu kıyasın teşhis
çıktısıyla iyileştirildi; diğer modeller yayımlandıkları hâliyle ölçüldü.

| # | model | geliştiren | boyut | TurkMorfBench | %95 GA | TurkishMMLU |
|---|---|---|---|---|---|---|
| 1 | Erk-14B *(v2)* | eCloud Tech. | 14B | **80,0** | 77,6–82,1 | 66,9 |
| 2 | turkish-gpt2-large | YTÜ COSMOS | 0,8B | **79,1** | 77,0–81,2 | 18,4 |
| 3 | kanarya-2b | Asafaya | 2B | **78,4** | 76,2–80,5 | 22,9 |
| 4 | Erk-32B *(v2)* | eCloud Tech. | 32B | **76,5** | 73,8–79,0 | 71,5 |
| 5 | Kumru-2B-Base | VNGRS | 2B | **76,2** | 74,1–78,3 | 17,0 |
| 6 | Kumru-2B | VNGRS | 2B | **76,2** | 74,0–78,3 | 19,6 |
| 7 | Turkcell-LLM-7b-v1 | Turkcell | 7B | **76,0** | 73,8–78,3 | 26,4 |
| 8 | Erk-14B *(v1)* | eCloud Tech. | 14B | **75,4** | 72,8–77,9 | 67,2 |
| 9 | Qwen3.8-27B (taban) | Alibaba | 27B | **75,4** | 73,1–77,8 | 70,2 |
| 10 | Turkish-Gemma-9b-v0.1 | YTÜ COSMOS | 9B | **75,2** | 72,7–77,7 | 60,3 |
| 11 | Erk-32B *(v1)* | eCloud Tech. | 32B | **74,9** | 72,3–77,5 | 71,0 |
| 12 | wiroai-turkish-llm-9b | WiroAI | 9B | **74,6** | 72,3–77,0 | 45,7 |
| 13 | Trendyol-LLM-7B-chat-v4.1.0 | Trendyol | 7B | **73,5** | 71,0–75,9 | 50,0 |
| 14 | Qwen3-32B (taban) | Alibaba | 32B | **73,4** | 70,7–75,9 | 67,6 |
| 15 | Turkish-Llama-8b-v0.1 | YTÜ COSMOS | 8B | **72,0** | 69,5–74,3 | 35,0 |
| 16 | Turkish-Llama-8b-Instruct-v0.1 | YTÜ COSMOS | 8B | **70,2** | 67,5–72,7 | 42,2 |
| 17 | Trendyol-LLM-7b-chat-v1.0 | Trendyol | 7B | **67,6** | 65,2–69,9 | 29,9 |

İlk sıralar istatistiksel olarak beraberlik bandındadır; iki modeli karşılaştırırken aralıkların çakışmasına
değil, eşli farkın kümeli önyüklemesine bakılır (`esli_fark`). Morfoloji parametre sayısıyla ölçeklenmez:
TurkishMMLU'da şans düzeyindeki 0,8–2B modeller morfolojide 32B modellerle aynı banttadır.

**Sohbet protokolü.** Aynı 1.836 çekirdek madde, sohbet modellerine istem olarak sorulur: gövde ve harfli adaylar verilir, model yalnız doğru adayın harfini yazar. Sohbet şablonu, düşünme kapalı, açgözlü çözme, en fazla 512 jeton. Harf, cevabın kendisinden okunur: tek harf ya da harfle başlayan cevap; şıkları tek tek inceleyen cevapta "doğru cevap: C" gibi açık ifade. Okunamayan cevap yanlış sayılır. Bu kip modelin talimata uyarak seçim yapma becerisini ölçer; log-olasılık tablosundan ayrı raporlanır.

| # | model | geliştiren | boyut | sohbet protokolü | %95 GA | gerçek gövde¹ | uydurma gövde¹ |
|---|---|---|---|---|---|---|---|
| 1 | Gemma-4-31B-it | Google | 31B | **79,2** | 76,8–81,5 | 95,0 | 86,3 |
| 2 | Gemma-4-26B-A4B-it | Google | 26B (MoE) | **78,4** | 76,2–80,6 | 92,2 | 85,5 |
| 3 | Erk Law | eCloud Tech. | 27B | **74,3** | 71,6–76,8 | 93,6 | 82,1 |
| 4 | Erk-32B *(v2)* | eCloud Tech. | 32B | **72,4** | 69,8–74,9 | 89,0 | 77,9 |
| 5 | Turkish-Gemma-9b-v0.1 | YTÜ COSMOS | 9B | **68,4** | 65,8–70,8 | 84,4 | 69,5 |
| 6 | Erk-14B *(v2)* | eCloud Tech. | 14B | **67,9** | 65,4–70,3 | 82,8 | 70,3 |
| 7 | Mizan-27B | Alican Kiraz | 27B | **67,9** | 65,3–70,3 | 80,6 | 70,9 |
| 8 | Erk-14B *(v1)* | eCloud Tech. | 14B | **65,5** | 62,8–67,9 | 80,0 | 66,7 |
| 9 | Qwen3-32B | Alibaba | 32B | **65,4** | 62,7–68,0 | 83,0 | 71,1 |
| 10 | Qwen3.8-27B | Alibaba | 27B | **58,7** | 56,1–61,3 | 74,0 | 62,9 |
| 11 | wiroai-turkish-llm-9b | WiroAI | 9B | **57,4** | 54,9–59,7 | 68,6 | 59,4 |
| 12 | Turkish-Llama-8b-Instruct-v0.1 | YTÜ COSMOS | 8B | **51,2** | 48,6–53,7 | 63,6 | 51,8 |
| 13 | Trendyol-LLM-7B-chat-v4.1.0 | Trendyol | 7B | **47,8** | 45,5–50,2 | 54,0 | 41,6 |
| 14 | Trendyol-LLM-7b-chat-v1.0 | Trendyol | 7B | **36,3** | 34,1–38,4 | 39,4 | 32,1 |
| 15 | Kumru-2B | VNGRS | 2B | **33,4** | 31,3–35,6 | 31,6 | 31,3 |
| 16 | Turkcell-LLM-7b-v1 | Turkcell | 7B | **28,4** | 26,4–30,5 | 27,4 | 26,7 |

¹ Uydurma gövde yalnız ad çekimi, ad yuvası ve ek zinciri kovalarında bulunur; diğer 11 kova yalnız gerçek kelimedir. Gerçek–uydurma karşılaştırması bu üç kovada, 500 gerçek ve 498 uydurma maddede yapılır.

Türkçe için geliştirilen modeller arasında en yüksek puan Erk Law'dadır; tabanı Qwen3.8-27B'nin 15,6 puan [+13,4; +17,7] önündedir. Eşli kümeli farklar: Gemma-4-31B-it, Erk Law'ın +4,9 [+2,8; +7,1], Gemma-4-26B-A4B-it +4,1 [+1,9; +6,4] önünde; Erk Law, Erk-32B v2 ile +1,9 [−0,2; +4,0], Turkish-Gemma ile +5,9 [+3,8; +8,1], Mizan-27B ile +6,4 [+4,2; +8,6]. Taban modeller (sohbet şablonu yok) bu tabloda yer almaz. Mizan-27B yalnız Q4_K_M GGUF olarak yayımlandığı için tam ağırlığa geri çevrilerek ölçüldü. Qwen3.6-27B düşünme kapalıyken de uzun açıklama yazdığından 512 jetonluk sınırda cevaplarının çoğu harfe ulaşmadan kesildi; bu yüzden tabloya alınmadı. Cevaplar ve betikler: `sonuclar/sohbet/`.


**Sonuç kurala bağlı değil.** 15 modelde `harf`, `ham` ve `jeton` aynı uçları
verir (ilk iki ve son üç sıra aynı); `ham` 1–4, `jeton` 2–16 puan aşağıda kalır.
`pmi` ve `pmi_harf` 21–51 aralığına çöker: koşulsuz olasılıkla normalleştirmek,
ortak gövdeyi paylaşan adaylar arasındaki ayrımı yok eder; bu iki kural görev için
uygun değildir ve pakette okuyucunun görmesi için durur. Tasarım etkisi modelden
modele 1,1× ile 1,3× arasındadır.

**İnsan tavanı: %79,1 [%75,5 – %82,5].** Aynı maddeler ana dili Türkçe olan
kişilere [morf.e-cloud.web.tr](https://morf.e-cloud.web.tr) üzerinden sorulur;
6 geçerli değerlendirici, 592 yargı, hücre kümeli aralık; toplama sürüyor.
Katılımcı taraması önceden yazılı üç ölçütle yapılır ve sonuca bakılarak
değiştirilmez: en az 10 cevap, soru başına medyan süre ≥ 3 s, kendi şans
düzeyini tek yönlü binom testiyle (α = 0,001) geçme. 12 katılımcının 6'sı bu
ölçütlerle elenmiştir. Model ile insan aynı maddelerde: eCloud Tech.'in AIGENCY V4
modeli aynı arayüzden 515 maddenin tamamına cevap verdi; **AIGENCY V4 %69,9,
geçerli insanlar %79,1**. Bütün sayılar `insan_ozet.py` ile üretilir.

**Tokenizer etkisi.** Yerel ağırlıklarla koşulduğunda rapor, doğruluğu sözlüğün
gövdeyi bütün tutup tutmadığına göre ayırır ve parçalanmanın puan maliyetini
verir. Türkçede jeton başına bölen bir ölçüde tam sözcük jetonlu küçük modeller
en çok kaybeder; `harf` bu yüzden birincil kuraldır.

### Kendi modelinizi ölçün ve gönderin

- **lm-evaluation-harness:** [`lm_eval_gorevi/turkmorfbench`](https://github.com/ecloudtechnology/turkmorfbench/tree/main/lm_eval_gorevi/turkmorfbench) görevi aynı istemi ve karakter normalleştirmesini kullanır.
- **Liderlik tablosu:** `turkmorfbench gonder` ham çıktıyı üretir, `turkmorfbench dogrula` denetleyip puanlar. Kurallar
  bütün modeller için aynıdır: [GONDERIM.md](https://github.com/ecloudtechnology/turkmorfbench/blob/main/GONDERIM.md)
- **Altın cevap denetimi:** bağımsız uzmanlar için kör denetim protokolü [denetim/PROTOKOL.md](https://github.com/ecloudtechnology/turkmorfbench/blob/main/denetim/PROTOKOL.md) dosyasındadır.
- TurkMorfBench'i sürdüren eCloud Tech., tablodaki Erk ve Erk Law modellerinin de geliştiricisidir.

### Bilinen sınırlar

- `ek_zinciri` kovası 3.6 çekirdeğinde 15 modelin 13'ünde ≥%96: ayırt etmiyor.
  Kova hariç sıralama aynıdır; bir sonraki veri sürümünde çeldiriciler bağlamla
  uyuşmayan dilbilgisel zincirler olacak.
- `istisna_kaynastirma_istisna` iki maddedir (suyu, neyi); tek başına yorumlanmaz.
- İnsan tavanı ön okumadır; uydurma gövdede insan performansı için henüz iddia yok.
- Puanlama kuralının kalan uzunluk yanlılığı (%39,7–45,6, altında %37,4) raporlanır.

### Sürümler

Güncel sürüm 3.9.2'dir (veri 3.6.0, puanlama 3.7.0, güven aralığı kümelemesi 3.8.1); 3.8.1 sonuçlarıyla doğrudan karşılaştırılır. Veri ya da puanlama kodunu değiştiren her
sürüm `CHANGELOG.md`'de gerekçesiyle kayıtlıdır; farklı veri sürümlerinin
sayıları birbiriyle karşılaştırılmaz. Paket `tutarlilik.py` ile belge, veri ve
yayımlanan paket arasında tutarlılık denetiminden geçer.

---

## English

### What it measures

Turkish suffix selection follows strict rules — two-way and four-way vowel
harmony, consonant assimilation, lenition, buffer consonants — with lexical
exceptions (`burun → burnu`, `kalp → kalbi`, `ret → reddi`) and
pronunciation-driven suffixes (`TCDD'yi`, `2026'da`) on top. TurkMorfBench
measures each separately and reports **which one fails** (bucket table above).

Two tiers: `cekirdek` (1,836 items, bucket-balanced, runs in minutes, for
diagnosis) and `tam` (466,517 items, the full designed coverage). The core tier
is deliberately balanced, not an unbiased sample of the full set; do not compare
the two.

### Design

**Nonce (wug) stems.** A real word can be inflected from memory; *zakak* or
*vısep* appear in no corpus and can only be inflected from the rule. Real and
nonce stems sit side by side in the same phonological environments; where
Turkish has no real word, nonce stems fill the environment.

**Designed coverage.** The axes that determine suffix selection are crossed
first — final vowel (8) × final-sound class (8) × syllable count (3) × internal
harmony (2) = **320 cells** — and stems are generated to fill them; circumflex vowels (â, î, û) add 120
more cells. 39 of the 320 cells contain no real Turkish word; the benchmark
tests them with nonce stems.

**Gold data.** Generated by the rule engine, never by a language model. Lexical
irregularity flags come from the [Zemberek](https://github.com/ahmetaa/zemberek-nlp)
dictionary (Apache-2.0); its analyser is not used. The engine carries 270
hand-written gold assertions, all passing. All 283 items of the three
exception buckets (vowel drop, inverse harmony, consonant doubling) are verified
character-for-character against the [TDK dictionary](https://sozluk.gov.tr);
stems for which TDK gives no form or more than one are excluded.

**Independent external check.** The engine is run against the Universal
Dependencies Turkish treebanks (BOUN, IMST, Penn): on the 25,681 (lemma, slot)
pairs all three annotate identically it reproduces the attested surface form
**91.5%** verbatim and **93.9%** after spelling normalisation (apostrophes and
circumflex usage differ between treebanks); both figures are reported.

### Protocol

**Forced choice** is the primary mode: the gold form against same-depth
rule-violation distractors, scored by log-likelihood, no output parsing. Options
are shuffled by an item-derived permutation (`altin_sira`). Free generation is
secondary and reports "unreadable" separately from "wrong".

**Scoring.** A candidate is scored by the sum of `log P(candidate | prompt)`
divided by its **character count** (`harf`). Characters are tokenizer-independent;
dividing by tokens penalises models by how many pieces they cut a word into. The
rule was chosen for length bias: the gold is the shortest candidate in 37.4% of
core items with unequal lengths, and `harf` picks the shortest 39.7–45.6% of the
time across 17 models; the
residual bias is reported, not hidden. Local and remote backends apply the same
token-boundary rule; a remote `/v1/completions` endpoint must return
`text_offset`, otherwise measurement stops.

**Rule sensitivity.** `turkmorfbench.duyarlilik` runs the model once and derives
six rules from the same raw quantities: `ham`, `jeton`, `harf`, `pmi`, `pmi_harf`
and `esli`, a Copeland consensus of the five. When two systems are compared it
reports whether the sign of the difference changes from rule to rule.

**Confidence intervals.** 466,517 items are not 466,517 independent observations:
a stem yields dozens of items and a phonological cell binds hundreds of stems to
one rule. `turkmorfbench.istatistik` moves the resampling unit to the **cluster**
(stem: 32,140 clusters · phonological cell: 440 cells, with unlabelled items clustered by stem; 5,147 clusters in all) and measures the design effect
on every run. Two models are compared by a cluster bootstrap of the paired
difference (`esli_fark`), not by overlap of separate intervals.

### Findings

**Accuracy is 14–23 points lower on nonce stems.** All 17 models score lower on nonce stems than
on real stems (`harf` rule; compared within the three shared buckets, 500 real and 498 nonce items).
Models do not build the suffix from the rule alone; they also draw on the forms of familiar words.
In phonological cells with no real Turkish word, the gap is 13–27 points once the class of the
final sound is matched (120 nonce items).

**Leaderboard.** 3.6 core (1,836 items), `harf` rule, cell-clustered 95% CI (items without a cell label are clustered by stem), one pinned script, bf16, option order frozen.
TurkishMMLU: the same pinned script on 652 clean questions (five-way, chance 20%). Erk models were improved
using this benchmark's diagnostic output; the other models were measured as published.

| # | model | developer | size | TurkMorfBench | %95 CI | TurkishMMLU |
|---|---|---|---|---|---|---|
| 1 | Erk-14B *(v2)* | eCloud Tech. | 14B | **80.0** | 77.6–82.1 | 66.9 |
| 2 | turkish-gpt2-large | YTÜ COSMOS | 0,8B | **79.1** | 77.0–81.2 | 18.4 |
| 3 | kanarya-2b | Asafaya | 2B | **78.4** | 76.2–80.5 | 22.9 |
| 4 | Erk-32B *(v2)* | eCloud Tech. | 32B | **76.5** | 73.8–79.0 | 71.5 |
| 5 | Kumru-2B-Base | VNGRS | 2B | **76.2** | 74.1–78.3 | 17.0 |
| 6 | Kumru-2B | VNGRS | 2B | **76.2** | 74.0–78.3 | 19.6 |
| 7 | Turkcell-LLM-7b-v1 | Turkcell | 7B | **76.0** | 73.8–78.3 | 26.4 |
| 8 | Erk-14B *(v1)* | eCloud Tech. | 14B | **75.4** | 72.8–77.9 | 67.2 |
| 9 | Qwen3.8-27B (taban) | Alibaba | 27B | **75.4** | 73.1–77.8 | 70.2 |
| 10 | Turkish-Gemma-9b-v0.1 | YTÜ COSMOS | 9B | **75.2** | 72.7–77.7 | 60.3 |
| 11 | Erk-32B *(v1)* | eCloud Tech. | 32B | **74.9** | 72.3–77.5 | 71.0 |
| 12 | wiroai-turkish-llm-9b | WiroAI | 9B | **74.6** | 72.3–77.0 | 45.7 |
| 13 | Trendyol-LLM-7B-chat-v4.1.0 | Trendyol | 7B | **73.5** | 71.0–75.9 | 50.0 |
| 14 | Qwen3-32B (taban) | Alibaba | 32B | **73.4** | 70.7–75.9 | 67.6 |
| 15 | Turkish-Llama-8b-v0.1 | YTÜ COSMOS | 8B | **72.0** | 69.5–74.3 | 35.0 |
| 16 | Turkish-Llama-8b-Instruct-v0.1 | YTÜ COSMOS | 8B | **70.2** | 67.5–72.7 | 42.2 |
| 17 | Trendyol-LLM-7b-chat-v1.0 | Trendyol | 7B | **67.6** | 65.2–69.9 | 29.9 |

The top ranks are a statistical tie; compare two models by the cluster bootstrap of the paired difference
(`esli_fark`), not by interval overlap. Morphology does not scale with parameter count: 0.8–2B models at chance
on TurkishMMLU sit in the same band as 32B models on morphology.

**Chat protocol.** The same 1,836 core items are posed to chat models as a prompt: the stem and lettered candidates are given and the model writes only the letter of the correct candidate. Chat template, thinking off, greedy decoding, at most 512 tokens. The letter is read from the answer itself: a single letter or an answer that starts with one; in answers that go through the options one by one, an explicit statement such as "correct answer: C". Unreadable answers count as wrong. This mode measures choosing by following an instruction and is reported separately from the log-likelihood table.

| # | model | developer | size | chat protocol | 95% CI | real stems¹ | nonce stems¹ |
|---|---|---|---|---|---|---|---|
| 1 | Gemma-4-31B-it | Google | 31B | **79.2** | 76.8–81.5 | 95.0 | 86.3 |
| 2 | Gemma-4-26B-A4B-it | Google | 26B (MoE) | **78.4** | 76.2–80.6 | 92.2 | 85.5 |
| 3 | Erk Law | eCloud Tech. | 27B | **74.3** | 71.6–76.8 | 93.6 | 82.1 |
| 4 | Erk-32B *(v2)* | eCloud Tech. | 32B | **72.4** | 69.8–74.9 | 89.0 | 77.9 |
| 5 | Turkish-Gemma-9b-v0.1 | YTÜ COSMOS | 9B | **68.4** | 65.8–70.8 | 84.4 | 69.5 |
| 6 | Erk-14B *(v2)* | eCloud Tech. | 14B | **67.9** | 65.4–70.3 | 82.8 | 70.3 |
| 7 | Mizan-27B | Alican Kiraz | 27B | **67.9** | 65.3–70.3 | 80.6 | 70.9 |
| 8 | Erk-14B *(v1)* | eCloud Tech. | 14B | **65.5** | 62.8–67.9 | 80.0 | 66.7 |
| 9 | Qwen3-32B | Alibaba | 32B | **65.4** | 62.7–68.0 | 83.0 | 71.1 |
| 10 | Qwen3.8-27B | Alibaba | 27B | **58.7** | 56.1–61.3 | 74.0 | 62.9 |
| 11 | wiroai-turkish-llm-9b | WiroAI | 9B | **57.4** | 54.9–59.7 | 68.6 | 59.4 |
| 12 | Turkish-Llama-8b-Instruct-v0.1 | YTÜ COSMOS | 8B | **51.2** | 48.6–53.7 | 63.6 | 51.8 |
| 13 | Trendyol-LLM-7B-chat-v4.1.0 | Trendyol | 7B | **47.8** | 45.5–50.2 | 54.0 | 41.6 |
| 14 | Trendyol-LLM-7b-chat-v1.0 | Trendyol | 7B | **36.3** | 34.1–38.4 | 39.4 | 32.1 |
| 15 | Kumru-2B | VNGRS | 2B | **33.4** | 31.3–35.6 | 31.6 | 31.3 |
| 16 | Turkcell-LLM-7b-v1 | Turkcell | 7B | **28.4** | 26.4–30.5 | 27.4 | 26.7 |

¹ Nonce stems occur only in the noun inflection, noun buffer and suffix chain buckets; the other 11 buckets contain only real words. The real-versus-nonce comparison is made on these three buckets, 500 real and 498 nonce items.

Among models developed for Turkish, Erk Law has the highest score; it is 15.6 points [+13.4, +17.7] ahead of its base model, Qwen3.8-27B. Paired clustered differences: Gemma-4-31B-it is +4.9 [+2.8, +7.1] and Gemma-4-26B-A4B-it +4.1 [+1.9, +6.4] ahead of Erk Law; Erk Law is +1.9 [−0.2, +4.0] vs Erk-32B v2, +5.9 [+3.8, +8.1] vs Turkish-Gemma and +6.4 [+4.2, +8.6] vs Mizan-27B. Base models (no chat template) are not in this table. Mizan-27B is published only as a Q4_K_M GGUF and was measured after conversion back to full weights. Qwen3.6-27B writes long explanations even with thinking off, so most of its answers were cut off by the 512-token limit before reaching a letter; it is therefore left out. Answers and scripts: `sonuclar/sohbet/`.


**The result does not depend on the rule.** Across 15 models `harf`, `ham` and
`jeton` give the same ends of the ranking (top two, bottom three); `ham` sits 1–4
and `jeton` 2–16 points lower. `pmi` and `pmi_harf` collapse to 21–51: normalising
by the unconditional probability erases the distinction between candidates that
share a stem; they are unsuitable for this task and stay in the package so
readers can see it. The design effect ranges from 1.1× to 1.3× across models.

**Human ceiling: 79.1% [75.5 – 82.5].** The same items are put to native speakers
at [morf.e-cloud.web.tr](https://morf.e-cloud.web.tr); 6 valid raters, 592
judgments, cell-clustered interval, collection ongoing. Raters are screened by
three criteria fixed in advance and never adjusted after seeing the result: at
least 10 answers, median time per question ≥ 3 s, and accuracy above the rater's
own chance level on a one-sided binomial test (α = 0.001). 6 of 12 raters were
removed by these criteria. Model and humans on the same items: eCloud Tech.'s
AIGENCY V4 model answered all 515 items through the same interface; **AIGENCY V4
69.9%, valid humans 79.1%**. Every figure is produced by `insan_ozet.py`.

**Tokenizer effect.** With local weights the report splits accuracy by whether
the vocabulary kept the stem intact and states the cost of fragmentation in
points. Under a per-token score, small whole-word-token models lose the most;
this is why `harf` is the primary rule.

### Measure and submit your own model

- **lm-evaluation-harness:** the [`lm_eval_gorevi/turkmorfbench`](https://github.com/ecloudtechnology/turkmorfbench/tree/main/lm_eval_gorevi/turkmorfbench) task uses the same prompt and character normalisation.
- **Leaderboard:** `turkmorfbench gonder` produces raw output, `turkmorfbench dogrula` checks and scores it. The rules
  are the same for every model: [GONDERIM.md](https://github.com/ecloudtechnology/turkmorfbench/blob/main/GONDERIM.md)
- **Gold-answer audit:** the blind audit protocol for independent experts is in
  [denetim/PROTOKOL.md](https://github.com/ecloudtechnology/turkmorfbench/blob/main/denetim/PROTOKOL.md).
- eCloud Tech., which maintains TurkMorfBench, also develops the Erk and Erk Law models on the leaderboard.

### Known limits

- `ek_zinciri` scores ≥96% for 13 of 15 models on the 3.6 core and does not
  discriminate; the ranking without it is identical. The next data release will
  use grammatical chains that disagree with the context as distractors.
- `istisna_kaynastirma_istisna` has two items (suyu, neyi); not interpreted alone.
- The human ceiling is a preliminary reading; no claim yet on nonce stems.
- The residual length bias of the scoring rule (39.7–45.6% vs 37.4%) is reported.

### Versions

The current release is 3.9.2 (data 3.6.0, scoring 3.7.0, interval clustering 3.8.1); its results are directly comparable with 3.8.1. Every change to data or scoring code is recorded
with its rationale in `CHANGELOG.md`; figures from different data versions are not
comparable. `tutarlilik.py` checks documentation, data and the published package
against each other.

---

## Citation

```bibtex
@software{turkmorfbench2026,
  title     = {TurkMorfBench: A Diagnostic Morphology Benchmark for Turkish Language Models},
  author    = {{eCloud Tech.}},
  year      = {2026},
  version   = {3.9.2},
  doi       = {10.5281/zenodo.25641463},
  url       = {https://github.com/ecloudtechnology/turkmorfbench},
  note      = {Data: https://huggingface.co/datasets/ecloudtech/TurkMorfBench. A paper citation will replace this entry when published.}
}
```

**Data:** [huggingface.co/datasets/ecloudtech/TurkMorfBench](https://huggingface.co/datasets/ecloudtech/TurkMorfBench) ·
**Code:** [github.com/ecloudtechnology/turkmorfbench](https://github.com/ecloudtechnology/turkmorfbench)

Keywords: Turkish NLP, Türkçe doğal dil işleme, morphology benchmark, morfoloji
kıyası, vowel harmony, ünlü uyumu, wug test, agglutinative languages, LLM
evaluation, dil modeli değerlendirme, tokenizer analysis, subword segmentation.
