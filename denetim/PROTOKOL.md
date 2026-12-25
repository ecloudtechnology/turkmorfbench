# Kör altın cevap denetimi · Blind gold-answer audit

**Amaç.** Altın cevapların, model sonuçlarını görmeyen bağımsız uzmanlarca denetlenmesi.

**Denetçiler.** En az bir Türk dili / dilbilim uzmanı ve en az bir doğal dil işleme akademisyeni.
eCloud çalışanları ve tabloda modeli bulunan ekipler denetçi olamaz.

**Örneklem.** Çekirdek katmandan 322 madde: her kovadan 20; gerçek ve uydurma gövdeyi birlikte içeren üç
kovada 20 + 20; iki maddelik `istisna_kaynastirma_istisna` kovasının tamamı. Tohum `paket_uret.py` içindedir.

**Körleme.** Dosyada altın cevap, çeldirici adı ve model sonucu yoktur; şıklar yeniden karıştırılır. Veri seti
herkese açık olduğu için denetçilerden denetim bitene kadar veri setine ve birbirlerinin kararlarına
bakmamaları istenir.

**Kararlar.** A–E, “birden çok”, “hiçbiri”, “emin değilim”. Son üçü uyumsuz sayılır.

**Raporlama.** Denetçi başına uyum oranı ve %95 Wilson aralığı, kova kırılımı, denetçiler arası uyum ve itiraz
edilen maddelerin tamamı. Örneklem kovalara eşit dağıtıldığı için genel oran çekirdeğin ağırlıklı oranı değildir.
Boş bırakılan maddeler orana girmez; sayısı raporda yazılır.
**Sonuç ne olursa olsun yayımlanır.** Denetim gönüllüdür, ücret ödenmez.
Denetçilerin adı ve kurumu izinleriyle raporda ve proje sayfasında teşekkürle anılır.

**Düzeltme.** İtiraz edilen her madde TDK ve motor kurallarıyla incelenir; karar ve gerekçesi yayımlanır. Hata bir
kuraldan geliyorsa aynı kuralın ürettiği bütün maddeler düzeltilir, değişiklik yeni veri sürümüyle çıkar.

Araçlar: `paket_uret.py` (denetçi dosyası), `puanla.py` (rapor).

---

**English.** 322 core items, 20 per bucket (20 real + 20 nonce in the three mixed buckets; both items of the
two-item bucket). Auditors see the stem, the requested suffix and reshuffled candidates, never the gold answer,
distractor labels or model results. Because the dataset is public, auditors are asked not to consult it or each
other until they finish. eCloud staff and teams with models on the leaderboard cannot be auditors; at least one
auditor is a linguist and at least one an NLP academic. "More than one", "none" and "not sure" count as disagreement;
items left blank are excluded from the rate and their number is reported. Because buckets are sampled equally, the
overall rate is not the weighted rate of the core. We report
agreement per auditor with 95% Wilson intervals, per bucket and between auditors, and list every disputed item.
Auditors are unpaid volunteers and are credited by name and affiliation with their permission. **The result is published whatever it is.** Confirmed errors are corrected across all items produced by the same rule.
