# Değişiklik kaydı · Changelog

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
