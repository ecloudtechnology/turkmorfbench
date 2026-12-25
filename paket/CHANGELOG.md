# Değişiklik kaydı · Changelog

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
