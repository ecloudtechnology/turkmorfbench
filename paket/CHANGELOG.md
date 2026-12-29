# Değişiklik kaydı · Changelog

## Sonuçlar — 2026-12-29 · yeni modeller / new models

- Sohbet tablosuna DeepSeek-V4.1-Flash (84,4) ve Qwen3.8-Flash-Next (81,3) eklendi; Evren API'si üzerinden ölçüldü. Ham cevaplar ve Gemma-4-26B-A4B-it kontrolü: `sonuclar/sohbet/`. Paket, veri ve öbür puanlar değişmedi.
- DeepSeek-V4.1-Flash (84.4) and Qwen3.8-Flash-Next (81.3) were added to the chat table, measured through the Evren API. Raw answers and the Gemma-4-26B-A4B-it control: `sonuclar/sohbet/`. The package, the data and the other scores are unchanged.

## 3.10.1 — 2026-12-28 · sohbet cevabı okuyucusu / chat answer reader

Veri, log-olasılık puanlaması ve güven aralığı yöntemi değişmedi.

- **Son satırdaki harf.** Sohbet protokolünde açıklama yazıp son satıra yalnız şık harfini koyan cevaplar (`**D**`) artık okunur.
  Kural yalnız öbür kurallar sonuç vermediğinde işler; daha önce okunmuş hiçbir cevabın okunuşu değişmedi.
- Sohbet tablosunda yalnız Mizan-27B değişti: 67,9 → 68,1. Sıralama ve öbür 15 modelin puanı aynı.
- Yeni sınamalar: son satırdaki harfin okunması, açık cevap ifadesinin öncelikli kalması.

Data, log-likelihood scoring and the interval method are unchanged.

- **Letter on the last line.** In the chat protocol, answers that explain first and put only the option letter on the last line
  (`**D**`) are now read. The rule applies only when the other rules give no result; no previously read answer changed.
- In the chat table only Mizan-27B changed: 67.9 → 68.1. The ranking and the other 15 scores are the same.
- New tests: reading the letter on the last line, and an explicit answer statement keeping priority.

## 3.10.0 — 2026-12-27 · altın cevap düzeltmeleri / gold-answer corrections

Veri 3.7.0: tam küme 466.517 → 445.774, çekirdek 1.836 → 1.778 madde. Puanlama kuralı ve güven aralığı yöntemi değişmedi.

- **Düzeltilen altınlar.** Kararlar TDK'nin çekim gösterimine, TDK'nin göstermediği yerde 126 milyon sözcüklük
  metindeki kullanıma dayanır; iki kaynağın çeliştiği ya da ikisinin de sustuğu gövdenin tartışmalı biçimleri kümeden çıkarıldı.
  - ünsüzden sonra gelen k ve g: `mitinği` → `mitingi`, `bumeranğı` → `bumerangı`
  - yumuşamayan alıntılar: `mahkumiyede` → `mahkumiyete`, `implandı` → `implantı`
  - iyelikli birleşik isimler: `yeryüzünde`, `aslanağzına`, `dereotundan`
  - `su` ve `ne` iyelikte: `suma` → `suyuma`, `neme` → `neyime`
  - uyum kırıcı gövdelerde yapım ekinin ve ek zincirinin ilk eki: `hilkatsız` → `hilkatsiz`, `amirallar` → `amiraller`
  - çokluk anlamı taşıyan ya da çoğul iyelikli sözlük maddelerinin çekimi
- **Kapsam dışı.** Ad olarak çekimlenmeyen sözlük maddeleri, iyelikli yer adları ve okunuşu belirsiz kısaltmalar çıkarıldı.
- **Çekirdek alt kümedir.** Kalan 1.778 maddenin kimliği, şıkları ve şık sırası 3.6 çekirdeğiyle aynıdır. Eski ham
  çıktılar `turkmorfbench dogrula` ile yeniden puanlanır; çıkan 58 madde atlanır, model yeniden koşulmaz.
- **Tablolar yeniden hesaplandı.** Log-olasılık tablosunda sıralama aynı, puanlar 0,1–1,0 puan yükseldi (Erk-14B v2
  80,0 → 80,7). Sohbet tablosunda Mizan-27B (67,9) ile Erk-14B v2 (67,8) yer değiştirdi. İnsan tavanı %79,1 → %80,2.
- Motorun altın iddiaları 270'ten 297'ye çıktı; yayımlanan veri için ayrı biçim denetimi eklendi (`sinama/sinama_veri.py`).
- Bağımsız UD ağaç bankalarıyla uyum %91,5 → %91,6, yazım birleştirildikten sonra %93,9 → %94,1.

Data 3.7.0: full set 466,517 → 445,774 items, core 1,836 → 1,778. The scoring rule and interval method are unchanged.

- **Corrected golds.** Decisions follow the inflection shown by the TDK dictionary and, where TDK shows none, usage in a
  126-million-word text sample; disputed forms were removed where the two sources conflict or neither covers the stem.
  - k and g after a consonant: `mitinği` → `mitingi`, `bumeranğı` → `bumerangı`
  - loanwords without softening: `mahkumiyede` → `mahkumiyete`, `implandı` → `implantı`
  - possessive compounds: `yeryüzünde`, `aslanağzına`, `dereotundan`
  - `su` and `ne` with possessives: `suma` → `suyuma`, `neme` → `neyime`
  - the first derivational or chained suffix on harmony-breaking stems: `hilkatsız` → `hilkatsiz`, `amirallar` → `amiraller`
  - inflection of dictionary entries that are already plural or plural-possessive
- **Out of scope.** Entries not inflected as nouns, possessive place names and abbreviations with an unclear reading were removed.
- **The core is a subset.** The remaining 1,778 items keep the ids, candidates and candidate order of the 3.6 core. Earlier
  raw outputs are rescored with `turkmorfbench dogrula`; the 58 removed items are skipped and no model run is needed.
- **Tables recomputed.** The log-likelihood ranking is unchanged and scores rose by 0.1–1.0 points (Erk-14B v2
  80.0 → 80.7). In the chat table Mizan-27B (67.9) and Erk-14B v2 (67.8) swapped places. Human ceiling 79.1% → 80.2%.
- The engine's gold assertions grew from 270 to 297, and a separate form check of the published data was added (`sinama/sinama_veri.py`).
- Agreement with the independent UD treebanks: 91.5% → 91.6%, and 93.9% → 94.1% after spelling normalisation.

## 3.9.2 — 2026-12-26 · kolay kurulum ve Gemma-4-26B / simpler installation and Gemma-4-26B

Veri, puanlama ve önceki modellerin sonuçları değişmedi.

- Sohbet tablosuna Gemma-4-26B-A4B-it eklendi: 78,4 [76,2–80,6] (düşünme kapalı, diğer modellerle aynı ayarlar).
- `pip install "turkmorfbench[yerel]"` yerel ölçüm için gereken paketleri de kurar.
- Eksik pakette `olc` ve `gonder`, hangi paketlerin eksik olduğunu ve kurulum komutunu yazar.

Data, scoring and results for earlier models are unchanged.

- Gemma-4-26B-A4B-it added to the chat table: 78.4 [76.2–80.6] (thinking off, same settings as the other models).
- `pip install "turkmorfbench[local]"` also installs the packages needed for local measurement.
- When packages are missing, `olc` and `gonder` list them and print the install command.

## 3.9.1 — 2026-12-26 · tam küme indirmesi ve gerçek/uydurma farkı / full-set download and real–nonce gap

Çekirdek küme, puanlama, log-olasılık tablosu ve güven aralıkları değişmedi.

- `veri.yukle("tam")` ve `--katman tam`: tam küme artık 466.517 maddelik 3.6.0 verisinden, sabitlenmiş
  sürümden ve SHA-256 denetimiyle indirilir. 3.6.0–3.9.0 paketleri 465.241 maddelik önceki sürümü
  indiriyordu; bu paketlerle alınmış tam küme sonuçları yeniden ölçülmelidir.
- README: gerçek ve uydurma gövde farkı kova içinde yeniden hesaplandı: 17 modelde 14–23 puan
  (önceki metin 22–32). Gerçek kelimesi olmayan hücrelerde, son ses sınıfı eşitlendiğinde 13–27 puan
  (önceki metin 22–23).
- Sohbet tablosuna Gemma-4-31B-it eklendi: 79,2 [76,8–81,5] (düşünme kapalı, diğer modellerle aynı ayarlar).
- `sonuclar/harf/`: 17 modelin madde düzeyi doğru/yanlış kaydı ve farkı hesaplayan betik.

The core tier, scoring, log-likelihood table and confidence intervals are unchanged.

- `veri.yukle("tam")` and `--katman tam`: the full set is now downloaded from the 466,517-item 3.6.0 data,
  from a pinned revision with a SHA-256 check. Packages 3.6.0–3.9.0 downloaded the previous 465,241-item
  version; full-set results obtained with them should be measured again.
- README: the real–nonce gap was recomputed within buckets: 14–23 points across 17 models (previously
  stated as 22–32). In cells with no real word, 13–27 points once final-sound class is matched (previously 22–23).
- Gemma-4-31B-it added to the chat table: 79.2 [76.8–81.5] (thinking off, same settings as the other models).
- `sonuclar/harf/`: item-level correctness for the 17 models and the script that computes the gap.

## 3.9.0 — 2026-12-26 · açık gönderim ve harness görevi / open submissions and harness task

Veri, puanlama ve yayımlanan sayılar değişmedi.

- `turkmorfbench gonder` ve `turkmorfbench dogrula`: liderlik tablosu için ham çıktı üretimi, denetimi ve puanlaması.
- `turkmorfbench.sohbet`: sohbet protokolünün istemi ve cevap okuyucusu pakete girdi.
- `lm_eval_gorevi/`: lm-evaluation-harness görevi ve referans puanlayıcıyla eşdeğerlik raporu.
- `GONDERIM.md`, `denetim/` (kör altın cevap denetimi protokolü ve araçları), `.zenodo.json`.

Data, scoring and published figures are unchanged.

- `turkmorfbench gonder` and `turkmorfbench dogrula`: produce, check and score raw output for the leaderboard.
- `turkmorfbench.sohbet`: the chat protocol's prompt and answer reader are now part of the package.
- `lm_eval_gorevi/`: lm-evaluation-harness task with an equivalence report against the reference scorer.
- `GONDERIM.md`, `denetim/` (blind gold-answer audit protocol and tools), `.zenodo.json`.

## 3.8.1 — 2026-12-25 · güven aralığı kümelemesi / interval clustering

Veri ve puanlama değişmedi; bütün doğruluk sayıları ve sıralama 3.8.0 ile aynıdır.

- `istatistik.py`: `hucre` anahtarında hücre etiketi olmayan maddeler (istisna kovaları) artık
  gövdelerine göre kümelenir. 3.8.0'da bu maddeler tek bir kümede toplanıyordu (çekirdekte 838 madde);
  aralıklar bu yüzden geniş ve asimetrik çıkıyordu. Çekirdekte küme sayısı 339'dan 1.130'a çıkar,
  tasarım etkisi 1,1×–1,3× olur. Liderlik tablosu ve insan tavanı aralıkları bu yöntemle yeniden
  hesaplandı (insan tavanı %79,1 [75,5–82,5], 592 yargı).
- README: altın iddiası sayısı (270), gerçek kelimesi olmayan hücre sayısı (320 hücrenin 39'u; düzeltme
  imli ünlüler 120 hücre ekler), uzunluk yanlılığı (çekirdekte altın %37,4 en kısa, `harf` 17 modelde
  %39,7–45,6) veriden yeniden hesaplanan değerlerle güncellendi.

Data and scoring are unchanged; every accuracy figure and the ranking are identical to 3.8.0.

- `istatistik.py`: under the `hucre` key, items without a cell label (exception buckets) are now
  clustered by stem. In 3.8.0 they formed a single cluster (838 core items), which made intervals wide
  and asymmetric. Core cluster count rises from 339 to 1,130 and the design effect becomes 1.1×–1.3×.
  Leaderboard and human-ceiling intervals were recomputed this way (human ceiling 79.1% [75.5–82.5],
  592 judgments).
- README: the number of gold assertions (270), cells with no real word (39 of 320; circumflex vowels add
  120 cells) and length bias (gold shortest in 37.4% of core items, `harf` 39.7–45.6% across 17 models)
  were updated to values recomputed from the data.

## 3.8.0 — 2026-09-29 · birincil sürüm / primary release

Bu, TurkMorfBench'in dondurulmuş birincil sürümüdür: veri 466.517 madde (14 kova, çekirdek 1.836),
puanlama kuralı `harf` (karaktere bölünmüş log-olasılık), hücre kümeli güven aralıkları, altı kurallı
duyarlılık çözümlemesi, insan tavanı ölçümü ve 17 modellik liderlik tablosu (boyut ve TurkishMMLU
sütunlarıyla). Sonraki sürümler veri ya da puanlama kodunu değiştirirse yeni bir yayın sürümü numarası
alır ve önceki sürümün sayılarıyla karşılaştırılmaz.

This is the frozen primary release of TurkMorfBench: 466,517 items (14 buckets, 1,836-item core), the
`harf` scoring rule (character-normalised log-likelihood), cell-clustered confidence intervals, six-rule
sensitivity analysis, a human-ceiling measurement and a 17-model leaderboard (with size and TurkishMMLU
columns). Any later change to data or scoring code gets a new release number and is not compared with
figures from this one.
